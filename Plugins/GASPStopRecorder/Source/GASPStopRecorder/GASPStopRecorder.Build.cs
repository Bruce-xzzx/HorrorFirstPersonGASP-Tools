using UnrealBuildTool;

public class GASPStopRecorder : ModuleRules
{
    public GASPStopRecorder(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "Json", "PoseSearch", "BlendStack",
            "EnhancedInput", "InputCore", "AnimGraphRuntime", "GameplayTags"
        });
    }
}
