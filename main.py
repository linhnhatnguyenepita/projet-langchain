import os
from dotenv import load_dotenv

from agent import creer_agent, interroger_agent

load_dotenv()


SCENARIO_MEMOIRE = [
    "Donne-moi les infos du client Sophie Bernard.",
    "Quel produit lui recommandes-tu ?",
    "Calcule le prix TTC et dis-moi si elle peut se le permettre.",
]


def run_demo() -> None:
    print("Initialisation de l'agent...")
    agent = creer_agent()
    print("Agent prêt. Scénario de démonstration (mémoire conversationnelle) :\n")
    for question in SCENARIO_MEMOIRE:
        interroger_agent(agent, question)


if __name__ == "__main__":
    run_demo()
