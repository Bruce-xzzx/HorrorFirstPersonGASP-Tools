#include "StopFrame.h"

#include "Animation/AnimClassInterface.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimNodeReference.h"
#include "Animation/AnimSequence.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "PoseSearch/AnimNode_MotionMatching.h"
#include "PoseSearch/MotionMatchingAnimNodeLibrary.h"
#include "PoseSearch/PoseSearchDatabase.h"

namespace StopRecorder
{
static FSource ReadSource(const UObject* Asset, float Time)
{
    FSource Result;
    if (IsValid(Asset))
    {
        Result.Asset = Asset->GetPathName();
        if (Asset->IsA<UAnimSequence>() && FMath::IsFinite(Time) && Time >= 0.f)
        {
            Result.Seconds = Time;
        }
    }
    return Result;
}

static FString CaptureMotion(FFrame& Frame, USkeletalMeshComponent* Mesh)
{
    if (!Mesh || Mesh->IsRunningParallelEvaluation()) return TEXT("mesh_unavailable");
    UAnimInstance* Anim = Mesh->GetAnimInstance();
    if (!Anim) return TEXT("no_anim_instance");

    FGraphTraversalCounter Now;
    Now.Increment();
    if (!Anim->GetUpdateCounter().IsSynchronized_Frame(Now)) return TEXT("no_graph_update");
    const IAnimClassInterface* Class = IAnimClassInterface::GetFromClass(Anim->GetClass());
    if (!Class) return TEXT("no_anim_class");

    // Never retain a node reference across calls or pick arbitrarily between graphs.
    int32 Index = INDEX_NONE;
    const auto& Properties = Class->GetAnimNodeProperties();
    for (int32 I = 0; I < Properties.Num(); ++I)
    {
        if (Properties[I]->Struct == FAnimNode_MotionMatching::StaticStruct())
        {
            if (Index != INDEX_NONE) return TEXT("multiple_nodes");
            Index = I;
        }
    }
    if (Index == INDEX_NONE) return TEXT("no_node");
    EAnimNodeReferenceConversionResult Conversion;
    const auto Ref = UMotionMatchingAnimNodeLibrary::ConvertToMotionMatchingNode(
        FAnimNodeReference(Anim, Index), Conversion);
    const auto* Node = Ref.GetAnimNodePtr<FAnimNode_MotionMatching>();
    if (!Node || Node->AnimPlayers.IsEmpty()) return TEXT("no_player");

    // A graph update alone does not mean its locomotion branch ran this frame.
    // Limit support to the sample's ungrouped player. Do not dereference tick pointers.
    const UAnimationAsset* Front = Node->GetAnimAsset();
    const auto& Ticks = Anim->GetUngroupedActivePlayersRead();
    const UPTRINT Begin = reinterpret_cast<UPTRINT>(&Node->AnimPlayers[0]);
    if (!Front || !Ticks.ContainsByPredicate([Front, Begin](const FAnimTickRecord& Tick) {
        const UPTRINT Clock = reinterpret_cast<UPTRINT>(Tick.TimeAccumulator);
        return Tick.SourceAsset.Get() == Front && Clock >= Begin &&
            Clock - Begin <= sizeof(FBlendStackAnimPlayer) - sizeof(float);
    })) return TEXT("no_current_player_tick");

    for (const auto& Player : Node->AnimPlayers)
    {
        Frame.Stack.Add(ReadSource(Player.GetAnimationAsset(), Player.GetAccumulatedTime()));
    }

    FPoseSearchBlueprintResult Hit;
    bool Valid = false;
    UMotionMatchingAnimNodeLibrary::GetMotionMatchingSearchResult(Ref, Hit, Valid);
    if (!Valid || !Hit.SelectedDatabase.IsValid()) return TEXT("no_search_state");
    const auto& State = Node->GetMotionMatchingState();
    FSelection& Search = Frame.Search.Emplace();
    Search.Database = Hit.SelectedDatabase.Get()->GetPathName();
    Search.Selected = ReadSource(Hit.SelectedAnimation.Get(), Hit.SelectedTime);
    Search.PoseIndex = State.CurrentSearchResult.PoseIdx;
    Search.Jumped = State.bJumpedToPose;
    Search.Mirrored = Hit.bIsMirrored;
    return TEXT("observed");
}

void Capture(FFrame& Frame, APlayerController& PC, ACharacter& Character, const UInputAction* Action)
{
    check(IsInGameThread());
    const auto* Input = Cast<UEnhancedPlayerInput>(PC.PlayerInput);
    if (Input && Action && Action->ValueType == EInputActionValueType::Axis2D)
    {
        if (const FInputActionInstance* Instance = Input->FindActionInstanceData(Action))
        {
            Frame.Input = Instance->GetValue().Get<FVector2D>();
        }
    }
    if (const auto* Move = Character.GetCharacterMovement())
    {
        Frame.Velocity = Move->Velocity;
        Frame.Acceleration = Move->GetCurrentAcceleration();
        Frame.Mode = static_cast<uint8>(Move->MovementMode.GetValue());
        if (Move->MovementMode == MOVE_Custom) Frame.CustomMode = Move->CustomMovementMode;
    }
    if (PC.PlayerCameraManager && PC.GetViewTarget() == &Character)
    {
        FVector Position;
        FRotator Rotation;
        PC.GetPlayerViewPoint(Position, Rotation);
        Frame.Camera = FTransform(Rotation, Position);
    }
    Frame.MotionStatus = CaptureMotion(Frame, Character.GetMesh());
}
}
