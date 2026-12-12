#include "StopFrame.h"

#include "Async/Async.h"
#include "Containers/RingBuffer.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/FileManager.h"
#include "InputAction.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CoreDelegates.h"
#include "Misc/EngineVersion.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "Modules/ModuleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogStopRecorder, Log, All);

namespace StopRecorder
{
// Bounds apply even with time dilation, frame hitches or rapid re-entry.
constexpr int32 MaxHistory = 2048;
constexpr int32 MaxSamples = 4096;
constexpr int32 MaxActive = 16;
constexpr int32 MaxWrites = 16;

struct FSession
{
    FString Directory;
    FWindow Config;
    TWeakObjectPtr<ACharacter> Owner;
    TWeakObjectPtr<UInputAction> Action;
    TRingBuffer<FSample> History;
    TArray<FWindow> Active;
    bool Armed = false;
    int32 Releases = 0;
    int32 Snapshots = 0;
    int32 MissingInput = 0;
    int32 Truncated = 0;
    int32 Dropped = 0;
    int32 PeakHistory = 0;
    int32 PeakActive = 0;
    int32 Count = 0;
    uint64 LastFrame = MAX_uint64;
    double CpuSeconds = 0;
    double PeakCpu = 0;
};

class FRecorderModule final : public IModuleInterface
{
    TMap<UWorld*, TUniquePtr<FSession>> Sessions;
    TArray<TFuture<void>> Writes;
    TArray<IConsoleObject*> Commands;

    void Submit(FSession& S, FWindow&& Window)
    {
        Writes.RemoveAllSwap([](const TFuture<void>& Job) { return Job.IsReady(); });
        if (Writes.Num() >= MaxWrites)
        {
            ++S.Dropped;
            UE_LOG(LogStopRecorder, Error, TEXT("Writer full. Dropped window in %s"), *S.Config.Run);
            return;
        }
        const FString Name = Window.Anchor ? FString::Printf(TEXT("T%04d.json"), Window.Id)
            : FString::Printf(TEXT("snapshot%04d.json"), ++S.Snapshots);
        const FString Filename = S.Directory / Name;
        Writes.Add(Async(EAsyncExecution::ThreadPool, [Window = MoveTemp(Window), Filename]()
        {
            if (!WriteWindow(Window, Filename))
            {
                UE_LOG(LogStopRecorder, Error, TEXT("Write failed: %s"), *Filename);
                return;
            }
            UE_LOG(LogStopRecorder, Display, TEXT("Saved %s (%d samples)"), *Filename, Window.Samples.Num());
        }));
    }

    void Flush(FSession& S, const TCHAR* Reason)
    {
        for (auto& W : S.Active)
        {
            W.EndReason = Reason;
            Submit(S, MoveTemp(W));
        }
        S.Active.Reset();
        S.History.Reset();
        S.Armed = false;
    }

    void Start(const TArray<FString>& Args, UWorld* World)
    {
        if (!World || !World->IsGameWorld() || Sessions.Contains(World))
        {
            UE_LOG(LogStopRecorder, Warning, TEXT("Start in a game world with no active recorder."));
            return;
        }
        const FString Folder = Args.Num() > 0 ? Args[0] : TEXT("Sessions");
        double Pre = 0.5, Post = 2.0;
        if (Args.Num() > 4 || Folder.IsEmpty() || Folder.Len() > 48 ||
            !Folder.GetCharArray().ContainsByPredicate([](TCHAR C){ return FChar::IsAlnum(C); }) ||
            Folder.GetCharArray().ContainsByPredicate([](TCHAR C){
                return C && !FChar::IsAlnum(C) && C != '_' && C != '-';
            }) ||
            (Args.Num() > 1 && (!Args[1].IsNumeric() || !LexTryParseString(Pre, *Args[1]))) ||
            (Args.Num() > 2 && (!Args[2].IsNumeric() || !LexTryParseString(Post, *Args[2]))) ||
            !FMath::IsFinite(Pre) || !FMath::IsFinite(Post) || Pre < 0 || Pre > 5 || Post < 0 || Post > 10)
        {
            UE_LOG(LogStopRecorder, Error, TEXT("GSR.Start [folder] [pre 0..5] [post 0..10] [Axis2D object path]"));
            return;
        }
        auto Session = MakeUnique<FSession>();
        auto& Config = Session->Config;
        Config.Pre = Pre;
        Config.Post = Post;
        Config.Action = Args.Num() > 3 ? Args[3] : TEXT("/Game/Input/IA_Move.IA_Move");
        if (!FPackageName::IsValidObjectPath(Config.Action) || !Config.Action.Contains(TEXT(".")))
        {
            UE_LOG(LogStopRecorder, Error, TEXT("Supply a full input action object path."));
            return;
        }
        Config.Run = FGuid::NewGuid().ToString(EGuidFormats::Digits);
        Config.Engine = FEngineVersion::Current().ToString();
        Session->Directory = FPaths::ProjectSavedDir() / TEXT("GASPStopRecorder") / Folder / Config.Run;
        if (!IFileManager::Get().MakeDirectory(*Session->Directory, true))
        {
            UE_LOG(LogStopRecorder, Error, TEXT("Cannot create recorder directory."));
            return;
        }
        UE_LOG(LogStopRecorder, Display, TEXT("Started %s pre=%.3f post=%.3f"), *Session->Directory, Pre, Post);
        Sessions.Add(World, MoveTemp(Session));
    }

    void Snapshot(const TArray<FString>&, UWorld* World)
    {
        auto* Session = Sessions.Find(World);
        if (!Session || !(*Session)->History.Num())
        {
            UE_LOG(LogStopRecorder, Warning, TEXT("No samples for snapshot."));
            return;
        }
        FWindow W = (*Session)->Config;
        W.EndReason = TEXT("snapshot");
        for (const auto& F : (*Session)->History) W.Samples.Add(F);
        Submit(**Session, MoveTemp(W));
    }

    void Stop(UWorld* World)
    {
        auto* Session = Sessions.Find(World);
        if (!Session) return;
        FSession& S = **Session;
        Flush(S, TEXT("stopped"));
        UE_LOG(LogStopRecorder, Display, TEXT("Stopped %s frames=%d releases=%d missing_input=%d history_peak=%d active_peak=%d truncated=%d dropped=%d mean_us=%.3f max_us=%.3f"),
            *S.Config.Run, S.Count, S.Releases, S.MissingInput, S.PeakHistory, S.PeakActive,
            S.Truncated, S.Dropped, S.CpuSeconds * 1e6 / FMath::Max(1, S.Count), S.PeakCpu * 1e6);
        Sessions.Remove(World);
    }

    void OnCleanup(UWorld* World, bool, bool) { Stop(World); }
    void StopCommand(const TArray<FString>&, UWorld* World) { Stop(World); }

    void Tick(UWorld* World, ELevelTick Type, float Delta)
    {
        auto* Session = Sessions.Find(World);
        if (!Session) return;
        FSession& S = **Session;
        if (Type != LEVELTICK_All || UGameplayStatics::IsGamePaused(World) || Delta <= 0)
        {
            S.Armed = false;
            return;
        }
        if (S.LastFrame == GFrameCounter) return;
        S.LastFrame = GFrameCounter;
        const double StartTime = FPlatformTime::Seconds();
        auto* PC = UGameplayStatics::GetPlayerController(World, 0);
        auto* Character = PC && PC->IsLocalController() ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
        if (!Character || Character != S.Owner.Get())
        {
            Flush(S, TEXT("pawn_changed"));
            S.Owner = Character;
            if (!Character) return;
        }
        if (!S.Action.IsValid())
        {
            S.Action = FindObject<UInputAction>(nullptr, *S.Config.Action);
        }

        FSample F = MakeShared<FFrame, ESPMode::ThreadSafe>();
        F->Number = GFrameCounter;
        F->GameTime = World->GetTimeSeconds();
        F->Delta = Delta;
        F->Monotonic = StartTime;
        Capture(*F, *PC, *Character, S.Action.Get());
        Record(S, F);

        ++S.Count;
        const double Cost = FPlatformTime::Seconds() - StartTime;
        S.CpuSeconds += Cost;
        S.PeakCpu = FMath::Max(S.PeakCpu, Cost);
    }

    void Record(FSession& S, const FSample& F)
    {
        while (S.History.Num() && F->GameTime - S.History.First()->GameTime > S.Config.Pre)
            S.History.PopFront();

        if (!F->Input)
        {
            S.Armed = false;
            if (++S.MissingInput == 1)
                UE_LOG(LogStopRecorder, Warning, TEXT("No Axis2D sample for %s. No release inferred."), *S.Config.Action);
        }
        else if (F->Input->Y >= .2) S.Armed = true;
        else if (S.Armed && F->Input->Y <= .1)
        {
            S.Armed = false;
            F->ReleaseId = ++S.Releases;
            if (S.Active.Num() < MaxActive)
            {
                FWindow& W = S.Active.Add_GetRef(S.Config);
                W.Id = F->ReleaseId;
                W.Anchor = F;
                W.Samples.Reserve(S.History.Num() + 128);
                for (const auto& Earlier : S.History) W.Samples.Add(Earlier);
                S.PeakActive = FMath::Max(S.PeakActive, S.Active.Num());
            }
            else
            {
                ++S.Dropped;
                UE_LOG(LogStopRecorder, Error, TEXT("Window limit. Dropped trial %d"), S.Releases);
            }
        }

        // Overlapping windows share frames. Only their signed release offsets differ.
        for (int32 I = S.Active.Num() - 1; I >= 0; --I)
        {
            auto& W = S.Active[I];
            W.Samples.Add(F);
            const bool Done = F->GameTime - W.Anchor->GameTime >= W.Post;
            if (Done || W.Samples.Num() >= MaxSamples)
            {
                W.EndReason = Done ? TEXT("complete") : TEXT("sample_limit");
                if (!Done) ++S.Truncated;
                Submit(S, MoveTemp(W));
                S.Active.RemoveAtSwap(I, 1, EAllowShrinking::No);
            }
        }
        if (S.History.Num() >= MaxHistory)
        {
            S.History.PopFront();
            ++S.Truncated;
        }
        S.History.Add(F);
        S.PeakHistory = FMath::Max(S.PeakHistory, static_cast<int32>(S.History.Num()));
    }

    void Drain()
    {
        TArray<UWorld*> Worlds;
        Sessions.GetKeys(Worlds);
        for (UWorld* W : Worlds) Stop(W);
        for (auto& Job : Writes) Job.Wait();
        Writes.Reset();
    }

public:
    virtual void StartupModule() override
    {
        auto& Console = IConsoleManager::Get();
        using FCommand = FConsoleCommandWithWorldAndArgsDelegate;
        Commands.Add(Console.RegisterConsoleCommand(TEXT("GSR.Start"),
            TEXT("GSR.Start [folder] [pre seconds] [post seconds] [Axis2D object path]"),
            FCommand::CreateRaw(this, &FRecorderModule::Start)));
        Commands.Add(Console.RegisterConsoleCommand(TEXT("GSR.Stop"), TEXT("Finish recording this world."),
            FCommand::CreateRaw(this, &FRecorderModule::StopCommand)));
        Commands.Add(Console.RegisterConsoleCommand(TEXT("GSR.Snapshot"), TEXT("Save recent history without a release."),
            FCommand::CreateRaw(this, &FRecorderModule::Snapshot)));
        FWorldDelegates::OnWorldTickEnd.AddRaw(this, &FRecorderModule::Tick);
        FWorldDelegates::OnWorldCleanup.AddRaw(this, &FRecorderModule::OnCleanup);
        FCoreDelegates::OnEnginePreExit.AddRaw(this, &FRecorderModule::Drain);
    }

    virtual void ShutdownModule() override
    {
        FWorldDelegates::OnWorldTickEnd.RemoveAll(this);
        FWorldDelegates::OnWorldCleanup.RemoveAll(this);
        FCoreDelegates::OnEnginePreExit.RemoveAll(this);
        for (auto* Command : Commands) IConsoleManager::Get().UnregisterConsoleObject(Command);
        Commands.Reset();
        Drain();
    }
};
}

IMPLEMENT_MODULE(StopRecorder::FRecorderModule, GASPStopRecorder)
