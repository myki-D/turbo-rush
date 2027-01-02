// La vie de Lomé : rues, circulation autour du joueur, courses de taxi.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LomeAuto.h"
#include "LomeMonde.generated.h"

struct FLomeRue
{
	int32 A = 0, B = 0, Type = 1;
	float Demi = 400.f, Longueur = 0.f; // demi-largeur, longueur (cm)
	FString Nom;
	TArray<FVector2D> P;
};

UCLASS()
class LOMEDRIVING_API ALomeMonde : public AActor
{
	GENERATED_BODY()
public:
	ALomeMonde();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") TArray<FLomeModele> Modeles;
	/** Véhicules autour du joueur */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lome") int32 Nombre = 45;

	// Lu par l'affichage
	TArray<FLomeRue> Rues;
	FVector2D But = FVector2D::ZeroVector;
	FString Message, Lieu;
	int32 Etape = 0; // 0 : rien ; 1 : aller chercher le client ; 2 : le déposer
	int32 Argent = 5000;
	float Annonce = 0.f;
	FString RueDuJoueur;
	APawn* Joueur() const;

private:
	struct FLieu { FString Nom; FVector2D P; };
	struct FRepere { int32 Rue = 0; float S = 0.f; FVector2D P; };
	TArray<FLieu> Lieux;
	TArray<FRepere> Reperes;
	TArray<TArray<int32>> Sorties; // rues de chaque carrefour
	UPROPERTY() TArray<TObjectPtr<ALomeAuto>> Autos;
	UPROPERTY() TArray<TObjectPtr<ALomeAuto>> Reserve; // un véhicule à la fois par carrefour
	float Attente = 3.f, Prix = 0.f, Nettoyage = 0.f;
	bool Lire();
	void Tracer(ALomeAuto* A, int32 Rue, bool bVersB, float Depuis);
	void Suite(ALomeAuto* A);
	void Rendre(ALomeAuto* A);
	bool Poser(ALomeAuto* A, const FVector2D& Centre, float Mini, float Maxi);
	void Conduire(ALomeAuto* A, float Dt, const APawn* J);
	void Course(float Dt, const APawn* J);
	float Ecart(const FLomeRue& R, int32 Voie) const;
	FVector2D SurLaRoute(const FVector2D& P) const;
	void Dire(const FString& T, float Duree = 5.f) { Message = T; Annonce = Duree; }
};
