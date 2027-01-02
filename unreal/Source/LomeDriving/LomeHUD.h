// Compteur, argent, mini-carte, but de la course.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "LomeHUD.generated.h"

class ALomeMonde;

UCLASS()
class LOMEDRIVING_API ALomeHUD : public AHUD
{
	GENERATED_BODY()
public:
	virtual void DrawHUD() override;
	UPROPERTY() TObjectPtr<ALomeMonde> Monde;
private:
	void Texte(const FString& T, float X, float Y, float Taille, const FLinearColor& Couleur, float Ancre = 0.f);
	void Carte(float X, float Y, float R, const APawn* J);
};
