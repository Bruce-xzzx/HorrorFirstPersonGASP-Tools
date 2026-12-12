#include "StopFrame.h"

#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonWriter.h"

namespace StopRecorder
{
using FWriter = TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>;

static void WriteSource(FWriter& Out, const FSource& Source)
{
    if (Source.Asset.IsEmpty()) Out.WriteNull(TEXT("asset"));
    else Out.WriteValue(TEXT("asset"), Source.Asset);
    if (Source.Seconds) Out.WriteValue(TEXT("time_s"), static_cast<double>(Source.Seconds.GetValue()));
    else Out.WriteNull(TEXT("time_s"));
}

static void WriteVector(FWriter& Out, const TCHAR* Key, const TOptional<FVector>& Value)
{
    if (!Value)
    {
        Out.WriteNull(Key);
        return;
    }
    Out.WriteArrayStart(Key);
    Out.WriteValue(Value->X);
    Out.WriteValue(Value->Y);
    Out.WriteValue(Value->Z);
    Out.WriteArrayEnd();
}

static void WriteFrame(FWriter& Out, const FFrame& F, const FWindow& Window)
{
    Out.WriteObjectStart();
    Out.WriteValue(TEXT("frame"), static_cast<double>(F.Number));
    Out.WriteValue(TEXT("monotonic_s"), F.Monotonic);
    Out.WriteValue(TEXT("game_s"), F.GameTime);
    Out.WriteValue(TEXT("delta_s"), static_cast<double>(F.Delta));
    if (F.Input)
    {
        Out.WriteValue(TEXT("forward"), F.Input->Y);
        Out.WriteValue(TEXT("right"), F.Input->X);
    }
    else
    {
        Out.WriteNull(TEXT("forward"));
        Out.WriteNull(TEXT("right"));
    }
    if (F.ReleaseId) Out.WriteValue(TEXT("release_trial"), F.ReleaseId);
    else Out.WriteNull(TEXT("release_trial"));
    if (Window.Anchor) Out.WriteValue(TEXT("since_release_s"), F.GameTime - Window.Anchor->GameTime);
    else Out.WriteNull(TEXT("since_release_s"));
    WriteVector(Out, TEXT("velocity_cm_s"), F.Velocity);
    WriteVector(Out, TEXT("accel_cm_s2"), F.Acceleration);
    if (F.Mode) Out.WriteValue(TEXT("mode"), static_cast<int32>(F.Mode.GetValue()));
    else Out.WriteNull(TEXT("mode"));
    if (F.CustomMode) Out.WriteValue(TEXT("custom_mode"), static_cast<int32>(F.CustomMode.GetValue()));
    else Out.WriteNull(TEXT("custom_mode"));
    if (F.Camera)
    {
        WriteVector(Out, TEXT("camera_cm"), F.Camera->GetLocation());
        const FRotator R = F.Camera->Rotator();
        Out.WriteValue(TEXT("pitch_deg"), R.Pitch);
        Out.WriteValue(TEXT("yaw_deg"), R.Yaw);
        Out.WriteValue(TEXT("roll_deg"), R.Roll);
    }
    else
    {
        Out.WriteNull(TEXT("camera_cm"));
        Out.WriteNull(TEXT("pitch_deg"));
        Out.WriteNull(TEXT("yaw_deg"));
        Out.WriteNull(TEXT("roll_deg"));
    }
    Out.WriteValue(TEXT("motion_status"), F.MotionStatus);
    if (F.Search)
    {
        Out.WriteObjectStart(TEXT("search"));
        Out.WriteValue(TEXT("database"), F.Search->Database);
        WriteSource(Out, F.Search->Selected);
        if (F.Search->PoseIndex >= 0) Out.WriteValue(TEXT("pose_index"), F.Search->PoseIndex);
        else Out.WriteNull(TEXT("pose_index"));
        Out.WriteValue(TEXT("jumped"), F.Search->Jumped);
        Out.WriteValue(TEXT("mirrored"), F.Search->Mirrored);
        Out.WriteObjectEnd();
    }
    else Out.WriteNull(TEXT("search"));
    Out.WriteArrayStart(TEXT("players"));
    for (const FSource& Player : F.Stack)
    {
        Out.WriteObjectStart();
        WriteSource(Out, Player);
        Out.WriteObjectEnd();
    }
    Out.WriteArrayEnd();
    Out.WriteObjectEnd();
}

// Executed on a worker. The entire window contains only immutable copied values.
bool WriteWindow(const FWindow& W, const FString& Filename)
{
    FString Data;
    Data.Reserve(W.Samples.Num() * 1024);
    auto Out = TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Data);
    Out->WriteObjectStart();
    Out->WriteValue(TEXT("schema"), TEXT("gsr/1"));
    Out->WriteValue(TEXT("run"), W.Run);
    Out->WriteValue(TEXT("engine"), W.Engine);
    Out->WriteValue(TEXT("action"), W.Action);
    Out->WriteValue(TEXT("pre_s"), W.Pre);
    Out->WriteValue(TEXT("post_s"), W.Post);
    Out->WriteValue(TEXT("end_reason"), W.EndReason);
    if (W.Anchor)
    {
        Out->WriteValue(TEXT("trial"), W.Id);
        Out->WriteValue(TEXT("release_frame"), static_cast<double>(W.Anchor->Number));
    }
    else
    {
        Out->WriteNull(TEXT("trial"));
        Out->WriteNull(TEXT("release_frame"));
    }
    Out->WriteArrayStart(TEXT("frames"));
    for (const FSample& Frame : W.Samples) WriteFrame(*Out, *Frame, W);
    Out->WriteArrayEnd();
    Out->WriteObjectEnd();
    if (!Out->Close()) return false;
    const FString Tmp = Filename + TEXT(".tmp");
    return FFileHelper::SaveStringToFile(Data, *Tmp, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
        && IFileManager::Get().Move(*Filename, *Tmp, false);
}
}
