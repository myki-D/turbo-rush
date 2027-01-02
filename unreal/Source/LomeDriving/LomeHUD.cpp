#include "LomeHUD.h"
#include "LomeMonde.h"
#include "Engine/Canvas.h"
#include "CanvasItem.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Styling/CoreStyle.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

void ALomeHUD::Texte(const FString& T, float X, float Y, float Taille, const FLinearColor& Couleur, float Ancre)
{
	const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Bold", FMath::Max(6, FMath::RoundToInt(Taille * 0.6f)));
	double X0 = X;
	if (Ancre > 0.f && FSlateApplication::IsInitialized()) { X0 -= FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(T, F).X * Ancre; }
	FCanvasTextItem I(FVector2D(X0, Y), FText::FromString(T), F, Couleur);
	I.BlendMode = SE_BLEND_Translucent;
	I.EnableShadow(FLinearColor(0.f, 0.f, 0.f, 0.7f * Couleur.A), FVector2D(Taille * 0.05, Taille * 0.05));
	Canvas->DrawItem(I);
}

void ALomeHUD::Carte(float X, float Y, float R, const APawn* J)
{
	const FVector2D P(J->GetActorLocation());
	const double Cap = FMath::DegreesToRadians(J->GetActorRotation().Yaw), Co = FMath::Cos(Cap), Si = FMath::Sin(Cap), K = R / 26000.0; // 260 m de rayon
	const auto Vers = [&](const FVector2D& Q) { const FVector2D D = Q - P; return FVector2D((-D.X * Si + D.Y * Co) * K, -(D.X * Co + D.Y * Si) * K); }; // l'avant en haut
	DrawRect(FLinearColor(0.02f, 0.03f, 0.04f, 0.72f), X - R, Y - R, 2.f * R, 2.f * R);
	for (const FLomeRue& Rue : Monde->Rues)
	{
		if (Rue.Type > 3) { continue; }
		for (int32 i = 1; i < Rue.P.Num(); ++i)
		{
			if (FVector2D::DistSquared(Rue.P[i], P) > 42000.0 * 42000.0) { continue; }
			FVector2D A = Vers(Rue.P[i - 1]), B = Vers(Rue.P[i]);
			double T0 = 0.0, T1 = 1.0; // trait coupé au bord du cadre
			const FVector2D D = B - A;
			bool bDedans = true;
			for (int32 c = 0; c < 2 && bDedans; ++c)
			{
				const double O = c ? A.Y : A.X, V = c ? D.Y : D.X;
				if (FMath::Abs(V) < 1e-6) { bDedans = FMath::Abs(O) <= R; continue; }
				const double U0 = (-R - O) / V, U1 = (R - O) / V;
				T0 = FMath::Max(T0, FMath::Min(U0, U1));
				T1 = FMath::Min(T1, FMath::Max(U0, U1));
			}
			if (!bDedans || T0 >= T1) { continue; }
			const FVector2D A2 = A + D * T0, B2 = A + D * T1;
			DrawLine(X + A2.X, Y + A2.Y, X + B2.X, Y + B2.Y, Rue.Type == 0 ? FLinearColor(0.95f, 0.80f, 0.35f) : FLinearColor(0.75f, 0.78f, 0.80f), FMath::Max(1.5f, float(Rue.Demi * 2.0 * K * 0.8)));
		}
	}
	const float T = R * 0.06f;
	if (Monde->Etape > 0)
	{
		FVector2D B = Vers(Monde->But);
		const double M = FMath::Max(FMath::Abs(B.X), FMath::Abs(B.Y));
		if (M > R - T) { B *= (R - T) / M; }
		DrawRect(Monde->Etape == 1 ? FLinearColor(0.1f, 0.9f, 0.4f) : FLinearColor(1.f, 0.55f, 0.1f), X + B.X - T, Y + B.Y - T, 2.f * T, 2.f * T);
	}
	DrawLine(X, Y - T * 1.6f, X - T, Y + T, FLinearColor::White, 3.f);
	DrawLine(X, Y - T * 1.6f, X + T, Y + T, FLinearColor::White, 3.f);
	DrawLine(X - T, Y + T, X + T, Y + T, FLinearColor::White, 3.f);
}

void ALomeHUD::DrawHUD()
{
	Super::DrawHUD();
	const APawn* J = GetOwningPawn();
	if (!Canvas || !Monde || !J) { return; }
	const float W = Canvas->ClipX, H = Canvas->ClipY, U = H / 1080.f;
	const FLinearColor Blanc(1.f, 1.f, 1.f, 1.f), Or(1.f, 0.78f, 0.25f, 1.f);
	const int32 Kmh = FMath::RoundToInt(J->GetVelocity().Size() * 0.036);
	Texte(FString::FromInt(Kmh), W - 60.f * U, H - 190.f * U, 110.f * U, Blanc, 1.f);
	Texte(TEXT("km/h"), W - 60.f * U, H - 80.f * U, 34.f * U, Blanc, 1.f);
	Texte(FString::Printf(TEXT("%d F CFA"), Monde->Argent), W - 60.f * U, 40.f * U, 44.f * U, Or, 1.f);
	Carte(190.f * U, H - 190.f * U, 150.f * U, J);
	Texte(Monde->RueDuJoueur, 40.f * U, H - 385.f * U, 28.f * U, Blanc);
	if (Monde->Etape > 0)
	{
		const double D = FVector2D::Distance(FVector2D(J->GetActorLocation()), Monde->But) / 100.0;
		const FString T = FString::Printf(TEXT("%s  %d m"), *Monde->Lieu, FMath::RoundToInt(D));
		const FVector E = Project(FVector(Monde->But.X, Monde->But.Y, 350.0));
		if (E.Z > 0.0) { Texte(T, FMath::Clamp(float(E.X), 120.f * U, W - 120.f * U), FMath::Clamp(float(E.Y), 120.f * U, H - 260.f * U), 30.f * U, Or, 0.5f); }
		Texte(D < 11.0 ? FString(TEXT("Arr\u00eate-toi ici")) : T, W * 0.5f, 40.f * U, 36.f * U, Blanc, 0.5f);
	}
	if (Monde->Annonce > 0.f) { Texte(Monde->Message, W * 0.5f, H * 0.22f, 52.f * U, FLinearColor(1.f, 1.f, 1.f, FMath::Min(1.f, Monde->Annonce)), 0.5f); }
}
