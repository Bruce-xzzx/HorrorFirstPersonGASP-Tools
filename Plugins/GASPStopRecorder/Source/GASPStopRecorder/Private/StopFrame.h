#pragma once

#include "CoreMinimal.h"

class ACharacter;
class APlayerController;
class UInputAction;

namespace StopRecorder
{
struct FSource
{
    FString Asset;
    TOptional<float> Seconds; // Only UAnimSequence uses this clock here.
};

struct FSelection
{
    FString Database;
    FSource Selected;
    int32 PoseIndex = INDEX_NONE;
    bool Jumped = false;
    bool Mirrored = false;
};

struct FFrame
{
    uint64 Number = 0;
    double Monotonic = 0;
    double GameTime = 0;
    float Delta = 0;
    TOptional<FVector2D> Input;
    int32 ReleaseId = 0;
    TOptional<FVector> Velocity;
    TOptional<FVector> Acceleration;
    TOptional<uint8> Mode;
    TOptional<uint8> CustomMode;
    TOptional<FTransform> Camera;
    FString MotionStatus;
    TOptional<FSelection> Search;
    TArray<FSource> Stack;
};

using FSample = TSharedPtr<FFrame, ESPMode::ThreadSafe>;

struct FWindow
{
    FString Run;
    FString Action;
    FString Engine;
    double Pre = 0;
    double Post = 0;
    int32 Id = 0;
    FSample Anchor;
    TArray<FSample> Samples;
    FString EndReason;
};

void Capture(FFrame& Frame, APlayerController& PC, ACharacter& Character, const UInputAction* Action);
bool WriteWindow(const FWindow& Window, const FString& Filename);
}
