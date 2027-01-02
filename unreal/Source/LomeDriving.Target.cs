using UnrealBuildTool;

public class LomeDrivingTarget : TargetRules
{
	public LomeDrivingTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("LomeDriving");
	}
}
