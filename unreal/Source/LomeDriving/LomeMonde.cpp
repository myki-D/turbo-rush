#include "LomeMonde.h"
#include "LomeHUD.h"
#include "Algo/Reverse.h"
#include "Components/SceneComponent.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	FVector2D Point(const TArray<FVector2D>& P, const TArray<float>& C, float S, FVector2D& Sens)
	{
		int32 i = 1;
		while (i < P.Num() - 1 && C[i] < S) { ++i; }
		const float L = FMath::Max(1.f, C[i] - C[i - 1]);
		Sens = (P[i] - P[i - 1]).GetSafeNormal();
		return P[i - 1] + (P[i] - P[i - 1]) * FMath::Clamp((S - C[i - 1]) / L, 0.f, 1.f);
	}
	void Cumuler(const TArray<FVector2D>& P, TArray<float>& C)
	{
		C.Reset();
		float S = 0.f;
		for (int32 i = 0; i < P.Num(); ++i)
		{
			if (i > 0) { S += FVector2D::Distance(P[i], P[i - 1]); }
			C.Add(S);
		}
	}
	FVector2D Droite(const FVector2D& D) { return FVector2D(-D.Y, D.X); }
	float Produit(const FVector2D& A, const FVector2D& B) { return float(A.X * B.X + A.Y * B.Y); }
}

ALomeMonde::ALomeMonde()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Racine"));
}

APawn* ALomeMonde::Joueur() const
{
	const APlayerController* C = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	return C ? C->GetPawn() : nullptr;
}

bool ALomeMonde::Lire()
{
	FString T;
	if (!FFileHelper::LoadFileToString(T, *FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Donnees"), TEXT("routes.json")))) { return false; }
	TSharedPtr<FJsonObject> J;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), J) || !J.IsValid()) { return false; }
	int32 Noeuds = 0;
	for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("rues")))
	{
		const TSharedPtr<FJsonObject> O = V->AsObject();
		FLomeRue R;
		R.A = int32(O->GetNumberField(TEXT("a")));
		R.B = int32(O->GetNumberField(TEXT("b")));
		R.Type = int32(O->GetNumberField(TEXT("t")));
		R.Demi = float(O->GetNumberField(TEXT("l"))) * 100.f;
		R.Nom = O->GetStringField(TEXT("n"));
		const TArray<TSharedPtr<FJsonValue>>& P = O->GetArrayField(TEXT("p"));
		for (int32 i = 0; i + 1 < P.Num(); i += 2) { R.P.Add(FVector2D(P[i]->AsNumber() * 100.0, P[i + 1]->AsNumber() * 100.0)); }
		if (R.P.Num() < 2) { continue; }
		TArray<float> C;
		Cumuler(R.P, C);
		R.Longueur = C.Last();
		Noeuds = FMath::Max(Noeuds, FMath::Max(R.A, R.B) + 1);
		const int32 k = Rues.Add(R);
		if (R.Type < 4 && R.Longueur > 3000.f)
		{
			for (float s = 1000.f; s < R.Longueur - 1000.f; s += 2500.f)
			{
				FRepere Q;
				FVector2D D;
				Q.Rue = k;
				Q.S = s;
				Q.P = Point(R.P, C, s, D);
				Reperes.Add(Q);
			}
		}
	}
	Sorties.SetNum(Noeuds);
	Reserve.SetNum(Noeuds);
	for (int32 k = 0; k < Rues.Num(); ++k)
	{
		if (Rues[k].Type < 4) { Sorties[Rues[k].A].Add(k); Sorties[Rues[k].B].Add(k); }
	}
	for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("lieux")))
	{
		const TArray<TSharedPtr<FJsonValue>>& L = V->AsArray();
		FLieu Q;
		Q.Nom = L[0]->AsString();
		Q.P = FVector2D(L[1]->AsNumber() * 100.0, L[2]->AsNumber() * 100.0);
		Lieux.Add(Q);
	}
	return Reperes.Num() > 0;
}

void ALomeMonde::BeginPlay()
{
	Super::BeginPlay();
	if (!Lire())
	{
		UE_LOG(LogTemp, Error, TEXT("LOME  Content/Donnees/routes.json est introuvable ou illisible."));
		SetActorTickEnabled(false);
		return;
	}
	int32 Total = 0;
	for (const FLomeModele& M : Modeles) { Total += M.Caisse ? M.Part : 0; }
	static const FLinearColor Teintes[] = { FLinearColor(0.80f, 0.80f, 0.78f), FLinearColor(0.02f, 0.02f, 0.025f), FLinearColor(0.32f, 0.33f, 0.35f), FLinearColor(0.10f, 0.11f, 0.12f), FLinearColor(0.28f, 0.01f, 0.01f), FLinearColor(0.02f, 0.06f, 0.20f), FLinearColor(0.35f, 0.26f, 0.15f) };
	for (int32 i = 0; i < Nombre && Total > 0; ++i)
	{
		int32 k = FMath::RandRange(0, Total - 1);
		const FLomeModele* Choix = nullptr;
		for (const FLomeModele& M : Modeles)
		{
			if (!M.Caisse) { continue; }
			Choix = &M;
			k -= M.Part;
			if (k < 0) { break; }
		}
		FActorSpawnParameters Regle;
		Regle.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ALomeAuto* A = GetWorld()->SpawnActor<ALomeAuto>(FVector(0.0, 0.0, -50000.0 - 2000.0 * i), FRotator::ZeroRotator, Regle);
		if (!A) { continue; }
		A->Habiller(*Choix, Teintes[FMath::RandRange(0, 6)]);
		Autos.Add(A);
	}
	UE_LOG(LogTemp, Display, TEXT("LOME  rues %d, lieux %d, vehicules %d"), Rues.Num(), Lieux.Num(), Autos.Num());
	Dire(TEXT("Bienvenue \u00e0 Lom\u00e9"), 6.f);
}

float ALomeMonde::Ecart(const FLomeRue& R, int32 Voie) const
{
	return R.Type == 0 ? R.Demi * (Voie == 0 ? 0.73f : 0.27f) : R.Demi * 0.48f;
}

// Le chemin dans une rue, à droite, arrêté avant le carrefour ; raccordé en courbe au chemin déjà parcouru.
void ALomeMonde::Tracer(ALomeAuto* A, int32 k, bool bVersB, float Depuis)
{
	const FLomeRue& R = Rues[k];
	TArray<FVector2D> P = R.P;
	if (!bVersB) { Algo::Reverse(P); }
	TArray<float> C;
	Cumuler(P, C);
	const float Coupe = FMath::Min(R.Demi + 300.f, R.Longueur * 0.3f);
	const float D1 = R.Longueur - Coupe, D0 = FMath::Min(FMath::Max(Coupe, Depuis), D1 - 100.f), E = Ecart(R, A->Voie);
	TArray<FVector2D> L;
	const int32 N = FMath::Max(1, FMath::CeilToInt((D1 - D0) / 400.f));
	for (int32 i = 0; i <= N; ++i)
	{
		FVector2D D;
		const FVector2D Q = Point(P, C, FMath::Lerp(D0, D1, float(i) / N), D);
		L.Add(Q + Droite(D) * E);
	}
	TArray<FVector2D> Tout;
	if (A->Chemin.Num() > 1 && Depuis <= 0.f)
	{
		const FVector2D P0 = A->Chemin.Last(), T0 = (P0 - A->Chemin[A->Chemin.Num() - 2]).GetSafeNormal(), P3 = L[0], T3 = L.Num() > 1 ? (L[1] - L[0]).GetSafeNormal() : T0;
		const double F = FVector2D::Distance(P0, P3) * 0.4;
		for (int32 i = 0; i < 10; ++i)
		{
			const double t = i / 10.0, u = 1.0 - t;
			Tout.Add(P0 * (u * u * u) + (P0 + T0 * F) * (3.0 * u * u * t) + (P3 - T3 * F) * (3.0 * u * t * t) + P3 * (t * t * t));
		}
	}
	Tout.Append(L);
	A->Chemin = Tout;
	Cumuler(A->Chemin, A->Cumul);
	A->S = 0.f;
	A->Rue = k;
	A->bVersB = bVersB;
}

void ALomeMonde::Rendre(ALomeAuto* A)
{
	if (A->Carrefour >= 0 && Reserve[A->Carrefour] == A) { Reserve[A->Carrefour] = nullptr; }
	A->Carrefour = -1;
}

void ALomeMonde::Suite(ALomeAuto* A)
{
	const int32 N = A->bVersB ? Rues[A->Rue].B : Rues[A->Rue].A;
	TArray<int32> Choix;
	for (int32 k : Sorties[N]) { if (k != A->Rue) { Choix.Add(k); Choix.Add(k); if (Rues[k].Type <= 1) { Choix.Add(k); Choix.Add(k); } } }
	const int32 k = Choix.Num() ? Choix[FMath::RandRange(0, Choix.Num() - 1)] : A->Rue;
	const bool bVersB = k == A->Rue ? !A->bVersB : Rues[k].A == N;
	A->Voie = Rues[k].Type == 0 ? FMath::RandRange(0, 1) : 0;
	Tracer(A, k, bVersB, 0.f);
}

bool ALomeMonde::Poser(ALomeAuto* A, const FVector2D& Centre, float Mini, float Maxi)
{
	for (int32 i = 0; i < 60; ++i)
	{
		const FRepere& Q = Reperes[FMath::RandRange(0, Reperes.Num() - 1)];
		const double D = FVector2D::Distance(Q.P, Centre);
		if (D < Mini || D > Maxi) { continue; }
		bool bLibre = true;
		for (const ALomeAuto* B : Autos) { if (B != A && FVector2D::Distance(FVector2D(B->GetActorLocation()), Q.P) < 1800.0) { bLibre = false; break; } }
		if (!bLibre) { continue; }
		const bool bVersB = FMath::RandBool();
		Rendre(A);
		A->Voie = Rues[Q.Rue].Type == 0 ? FMath::RandRange(0, 1) : 0;
		A->Chemin.Reset();
		Tracer(A, Q.Rue, bVersB, bVersB ? Q.S : Rues[Q.Rue].Longueur - Q.S);
		FVector2D Sens;
		const FVector2D P = Point(A->Chemin, A->Cumul, 0.f, Sens);
		A->V = A->VMax * 0.6f;
		A->Bloque = A->Ignore = 0.f;
		A->Placer(P, Sens);
		return true;
	}
	return false;
}

void ALomeMonde::Conduire(ALomeAuto* A, float Dt, const APawn* J)
{
	const FVector2D P(A->GetActorLocation());
	float But_ = A->VMax * (Rues[A->Rue].Type == 0 ? 1.f : Rues[A->Rue].Type == 1 ? 0.85f : 0.6f);
	const float Reste = A->Cumul.Last() - A->S;
	But_ = FMath::Min(But_, FMath::Sqrt(450.f * 450.f + 2.f * 250.f * FMath::Max(0.f, Reste))); // ralentit au carrefour
	const bool bCourbe = A->Chemin.Num() > 11 && A->S < A->Cumul[10];
	if (bCourbe) { But_ = FMath::Min(But_, 520.f); }
	else if (Reste > 1800.f && A->S > 900.f) { Rendre(A); }
	if (!bCourbe && Reste < 1800.f) // réserve le carrefour, ou attend à l'entrée
	{
		const int32 N = A->bVersB ? Rues[A->Rue].B : Rues[A->Rue].A;
		if (Sorties[N].Num() > 2 && A->Carrefour != N)
		{
			if (!Reserve[N]) { Rendre(A); Reserve[N] = A; A->Carrefour = N; }
			else { But_ = FMath::Min(But_, Reste < 200.f ? 0.f : FMath::Sqrt(600.f * (Reste - 200.f))); }
		}
	}
	float Libre = 1e9f;
	const auto Voir = [&](const FVector2D& Q, float Long, float Large, bool bJoueur)
	{
		const FVector2D E = Q - P;
		const float Av = Produit(E, A->Dir), Co = FMath::Abs(Produit(E, Droite(A->Dir)));
		if (Av > 0.f && Av < 4500.f && Co < A->DemiLargeur + Large + (bJoueur ? 50.f : 25.f)) { Libre = FMath::Min(Libre, Av - A->DemiLongueur - Long - 180.f); }
	};
	A->Ignore = FMath::Max(0.f, A->Ignore - Dt);
	if (A->Ignore <= 0.f)
	{
		for (const ALomeAuto* B : Autos) { if (B != A && (B->bChoc || Produit(B->Dir, A->Dir) > -0.35f)) { Voir(FVector2D(B->GetActorLocation()), B->DemiLongueur, B->DemiLargeur, false); } }
	}
	if (J) { Voir(FVector2D(J->GetActorLocation()), 230.f, 95.f, true); }
	if (Libre < 1e8f) { But_ = FMath::Min(But_, Libre <= 0.f ? 0.f : FMath::Sqrt(2.f * 350.f * Libre)); }
	A->Bloque = But_ < 30.f ? A->Bloque + Dt : 0.f;
	if (A->Bloque > 9.f)
	{
		A->Bloque = 0.f;
		A->Ignore = 3.f;
		const int32 N = A->bVersB ? Rues[A->Rue].B : Rues[A->Rue].A;
		if (Reste < 1800.f) { Rendre(A); Reserve[N] = A; A->Carrefour = N; }
	} // deux voitures qui s'attendent : l'une passe
	A->V = But_ > A->V ? FMath::Min(But_, A->V + 220.f * Dt) : FMath::Max(But_, A->V - 750.f * Dt);
	A->S += A->V * Dt;
	if (A->S >= A->Cumul.Last()) { Suite(A); }
	FVector2D D1, D2;
	const FVector2D Ar = Point(A->Chemin, A->Cumul, A->S, D1), Av = Point(A->Chemin, A->Cumul, FMath::Min(A->S + A->DemiLongueur, A->Cumul.Last()), D2);
	FVector2D Sens = Av - Ar;
	Sens = Sens.Size() > 20.0 ? Sens.GetSafeNormal() : D1;
	Sens = (A->Dir + (Sens - A->Dir) * FMath::Min(1.f, Dt * 7.f)).GetSafeNormal();
	A->Rouler(Ar, Sens, A->V * Dt);
}

FVector2D ALomeMonde::SurLaRoute(const FVector2D& P) const
{
	double Mieux = 1e18;
	FVector2D R = P;
	for (const FRepere& Q : Reperes) { const double D = FVector2D::DistSquared(Q.P, P); if (D < Mieux) { Mieux = D; R = Q.P; } }
	return R;
}

void ALomeMonde::Course(float Dt, const APawn* J)
{
	const FVector2D P(J->GetActorLocation());
	const bool bArrete = J->GetVelocity().Size() < 150.0;
	if (Etape == 0)
	{
		Attente -= Dt;
		if (Attente > 0.f) { return; }
		for (int32 i = 0; i < 200; ++i)
		{
			const FRepere& Q = Reperes[FMath::RandRange(0, Reperes.Num() - 1)];
			const double D = FVector2D::Distance(Q.P, P);
			if (D > 15000.0 && D < 45000.0) { But = Q.P; Etape = 1; Lieu = TEXT("Client"); Dire(TEXT("Un client t'attend : va le chercher")); return; }
		}
		Attente = 5.f;
	}
	else if (bArrete && FVector2D::Distance(P, But) < 1100.0)
	{
		if (Etape == 1)
		{
			for (int32 i = 0; i < 100 && Lieux.Num() > 0; ++i)
			{
				const FLieu& L = Lieux[FMath::RandRange(0, Lieux.Num() - 1)];
				const FVector2D Q = SurLaRoute(L.P);
				const double D = FVector2D::Distance(Q, P);
				if (D < 30000.0 || D > 200000.0) { continue; }
				But = Q;
				Lieu = L.Nom;
				Prix = 500.f + float(D) / 100.f * 1.5f;
				Etape = 2;
				Dire(FString::Printf(TEXT("Direction : %s"), *L.Nom));
				return;
			}
		}
		else
		{
			const int32 Gain = FMath::RoundToInt(Prix / 50.f) * 50;
			Argent += Gain;
			Etape = 0;
			Attente = 8.f;
			Dire(FString::Printf(TEXT("Merci ! +%d F CFA"), Gain));
		}
	}
}

void ALomeMonde::Tick(float Dt)
{
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.1f);
	APlayerController* C = GetWorld()->GetFirstPlayerController();
	APawn* J = Joueur();
	if (!C || !J) { return; }
	if (!C->GetHUD() || !C->GetHUD()->IsA(ALomeHUD::StaticClass()))
	{
		C->ClientSetHUD(ALomeHUD::StaticClass());
	}
	if (ALomeHUD* H = Cast<ALomeHUD>(C->GetHUD())) { H->Monde = this; }
	Annonce = FMath::Max(0.f, Annonce - Dt);
	const FVector2D P(J->GetActorLocation());
	for (ALomeAuto* A : Autos)
	{
		const double D = FVector2D::Distance(FVector2D(A->GetActorLocation()), P);
		if (A->Rue < 0) { if (Poser(A, P, 4000.f, 28000.f)) { continue; } }
		else if (D > 33000.0 || (A->bChoc && D > 12000.0)) { Poser(A, P, 17000.f, 28000.f); }
		else if (!A->bChoc) { Conduire(A, Dt, J); }
		else { Rendre(A); }
	}
	Nettoyage -= Dt;
	if (Nettoyage <= 0.f) // la rue où l'on se trouve, deux fois par seconde
	{
		Nettoyage = 0.5f;
		double Mieux = 1e18;
		for (const FRepere& Q : Reperes) { const double D = FVector2D::DistSquared(Q.P, P); if (D < Mieux) { Mieux = D; RueDuJoueur = Rues[Q.Rue].Nom; } }
	}
	Course(Dt, J);
}
