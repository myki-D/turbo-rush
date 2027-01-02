// Un véhicule de la circulation : suit les rues, freine derrière les autres, se laisse pousser après un choc.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LomeAuto.generated.h"

class UBoxComponent;
class UStaticMesh;
class UStaticMeshComponent;

/** Un modèle de véhicule, rempli par vie.py. Roues : centres en centimètres, avant vers +X. */
USTRUCT(BlueprintType)
struct FLomeModele
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") FString Nom;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") TObjectPtr<UStaticMesh> Caisse = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") TObjectPtr<UStaticMesh> RoueGauche = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") TObjectPtr<UStaticMesh> RoueDroite = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") TArray<FVector> Roues;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") float Rayon = 35.f;
	/** km/h */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") float Vitesse = 45.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") float Masse = 1400.f;
	/** Part de ce modèle dans la circulation */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") int32 Part = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") bool bRepeindre = false;
};

UCLASS()
class LOMEDRIVING_API ALomeAuto : public AActor
{
	GENERATED_BODY()
public:
	ALomeAuto();
	void Habiller(const FLomeModele& M, const FLinearColor& Couleur);
	void Placer(const FVector2D& Sol, const FVector2D& Sens);
	void Rouler(const FVector2D& Sol, const FVector2D& Sens, float Avance);
	virtual void NotifyHit(UPrimitiveComponent* MyComp, AActor* Other, UPrimitiveComponent* OtherComp, bool bSelfMoved, FVector HitLocation, FVector HitNormal, FVector NormalImpulse, const FHitResult& Hit) override;

	// Conduite, tenue par ALomeMonde
	TArray<FVector2D> Chemin;
	TArray<float> Cumul;
	float S = 0.f, V = 0.f, VMax = 1200.f, Bloque = 0.f, Ignore = 0.f, DemiLongueur = 220.f, DemiLargeur = 90.f;
	int32 Rue = -1, Voie = 0, Carrefour = -1; // Carrefour : celui qu'il a réservé
	bool bVersB = true, bChoc = false;
	FVector2D Dir = FVector2D(1.0, 0.0);

private:
	UPROPERTY() TObjectPtr<UBoxComponent> Boite;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Corps;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Roues;
	float Hauteur = 80.f, Rayon = 35.f, Tour = 0.f, Masse = 1400.f;
};
