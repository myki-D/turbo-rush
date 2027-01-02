using UnrealBuildTool;

public class LomeDrivingEditorTarget : TargetRules
{
	public LomeDrivingEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("LomeDriving");
	}
}
