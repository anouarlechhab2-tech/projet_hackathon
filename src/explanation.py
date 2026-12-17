def explain(summary: dict) -> str:
    p=summary["probability_improve"]*100
    direction="améliore" if summary["mean"]>=0 else "réduit"
    return (f"Sur {summary['n']:,} scénarios simulés, la décision {direction} la marge de {abs(summary['mean']):.2f} € en moyenne par mois par rapport à la situation initiale. La probabilité simulée d'une amélioration est de {p:.1f} %. Le résultat dépend notamment de l'élasticité supposée. Cette simulation explore des hypothèses : ce n'est pas une prédiction certaine.")
