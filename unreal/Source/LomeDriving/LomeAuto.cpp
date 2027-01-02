#include "LomeAuto.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInstanceDynamic.h"

ALomeAuto::ALomeAuto()
{
	PrimaryActorTick.bCanEverTick = false;
	Boite = CreateDefaultSubobject<UBoxComponent>(TEXT("Boite"));
	RootComponent = Boite;
	Boite->SetMobility(EComponentMobility::Movable);
	Boite->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Boite->SetNotifyRigidBodyCollision(true);
	Corps = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Corps"));
	Corps->SetupAttachment(RootComponent);
	Corps->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	for (int32 i = 0; i < 4; ++i)
	{
		UStaticMeshComponent* R = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Roue%d"), i));
		R->SetupAttachment(RootComponent);
		R->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Roues.Add(R);
	}
}

void ALomeAuto::Habiller(const FLomeModele& M, const FLinearColor& Couleur)
{
	Corps->EmptyOverrideMaterials();
	Corps->SetStaticMesh(M.Caisse);
	const FBox B = M.Caisse->GetBoundingBox();
	const FVector Demi = B.GetExtent();
	DemiLongueur = Demi.X;
	DemiLargeur = Demi.Y;
	Rayon = FMath::Max(10.f, M.Rayon);
	Masse = M.Masse;
	VMax = M.Vitesse / 3.6f * 100.f * FMath::FRandRange(0.85f, 1.12f);
	const float Garde = 22.f; // la boîte ne touche pas le sol
	Hauteur = Garde + (B.Max.Z - Garde) * 0.5f;
	Boite->SetBoxExtent(FVector(Demi.X, Demi.Y * 0.94, (B.Max.Z - Garde) * 0.5));
	Corps->SetRelativeLocation(FVector(-B.GetCenter().X, 0.0, -Hauteur));
	for (int32 i = 0; i < Roues.Num(); ++i)
	{
		const bool bUtile = M.Roues.IsValidIndex(i);
		Roues[i]->SetVisibility(bUtile);
		if (!bUtile) { continue; }
		Roues[i]->SetStaticMesh(M.Roues[i].Y < 0.0 ? M.RoueGauche : M.RoueDroite);
		Roues[i]->SetRelativeLocation(M.Roues[i] + FVector(-B.GetCenter().X, 0.0, -Hauteur));
	}
	if (M.bRepeindre)
	{
		const int32 k = Corps->GetMaterialIndex(TEXT("peinture"));
		if (k != INDEX_NONE)
		{
			if (UMaterialInstanceDynamic* P = Corps->CreateDynamicMaterialInstance(k)) { P->SetVectorParameterValue(TEXT("BaseColorFactor"), Couleur); }
		}
	}
}

void ALomeAuto::Placer(const FVector2D& Sol, const FVector2D& Sens)
{
	if (bChoc) { Boite->SetSimulatePhysics(false); }
	bChoc = false;
	Dir = Sens;
	SetActorLocationAndRotation(FVector(Sol.X, Sol.Y, Hauteur + 2.0), FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(Sens.Y, Sens.X)), 0.0), false, nullptr, ETeleportType::TeleportPhysics);
}

void ALomeAuto::Rouler(const FVector2D& Sol, const FVector2D& Sens, float Avance)
{
	Dir = Sens;
	SetActorLocationAndRotation(FVector(Sol.X, Sol.Y, Hauteur + 2.0), FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(Sens.Y, Sens.X)), 0.0));
	Tour = FMath::Fmod(Tour + FMath::RadiansToDegrees(Avance / Rayon), 360.f);
	for (UStaticMeshComponent* R : Roues) { R->SetRelativeRotation(FRotator(-Tour, 0.f, 0.f)); }
}

void ALomeAuto::NotifyHit(UPrimitiveComponent* MyComp, AActor* Other, UPrimitiveComponent* OtherComp, bool bSelfMoved, FVector HitLocation, FVector HitNormal, FVector NormalImpulse, const FHitResult& Hit)
{
	Super::NotifyHit(MyComp, Other, OtherComp, bSelfMoved, HitLocation, HitNormal, NormalImpulse, Hit);
	APawn* P = Cast<APawn>(Other);
	if (bChoc || !P) { return; }
	const FVector Ecart = P->GetVelocity() - FVector(Dir.X, Dir.Y, 0.0) * V;
	if (Ecart.Size() < 250.0) { return; }
	bChoc = true;
	Boite->SetSimulatePhysics(true);
	Boite->SetMassOverrideInKg(NAME_None, Masse, true);
	Boite->SetPhysicsLinearVelocity(FVector(Dir.X, Dir.Y, 0.0) * V + Ecart * 0.45);
	V = 0.f;
}
