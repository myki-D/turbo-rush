using UnrealBuildTool;

public class LomeDriving : ModuleRules
{
	public LomeDriving(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "Json", "PhysicsCore", "Slate", "SlateCore" });
	}
}
