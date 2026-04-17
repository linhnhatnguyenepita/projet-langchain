import os

from langchain_classic.tools import Tool
from langchain_core.tools import StructuredTool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_experimental.tools import PythonREPLTool

from tools.database import rechercher_client, rechercher_produit
from tools.finance import obtenir_cours_action, obtenir_cours_crypto
from tools.calcul import (
    calculer_interets_composes,
    calculer_marge,
    calculer_mensualite_pret,
    calculer_tva,
)
from tools.api_publique import convertir_devise
from tools.text import extraire_mots_cles, formater_rapport, resumer_texte
from tools.recommandation import recommander_produits
from tools.portefeuille import calculer_portefeuille


def _tva(prix_ht: float, taux_tva: float) -> str:
    return calculer_tva(f"{prix_ht},{taux_tva}")


def _interets(capital: float, taux_annuel: float, duree_annees: int) -> str:
    return calculer_interets_composes(f"{capital},{taux_annuel},{duree_annees}")


def _marge(prix_vente: float, cout_achat: float) -> str:
    return calculer_marge(f"{prix_vente},{cout_achat}")


def _mensualite(capital: float, taux_annuel: float, duree_mois: int) -> str:
    return calculer_mensualite_pret(f"{capital},{taux_annuel},{duree_mois}")


def _devise(montant: float, devise_source: str, devise_cible: str) -> str:
    return convertir_devise(f"{montant},{devise_source},{devise_cible}")


def _recommander(budget: float, categorie: str, type_compte: str) -> str:
    return recommander_produits(f"{budget},{categorie},{type_compte}")


# ATTENTION SECURITE : PythonREPLTool exécute du code arbitraire.
# Ne jamais utiliser en production sans sandbox.
python_repl = PythonREPLTool()
python_repl.description = (
    "Exécute du code Python pour des calculs complexes ou traitements "
    "de données non couverts par les autres outils. "
    "Entrée : code Python valide sous forme de chaîne."
)


def _build_tools() -> list:
    outils = [
        Tool(
            name="rechercher_client",
            func=rechercher_client,
            description=(
                "Recherche un client par nom ou ID (ex: C001). "
                "Retourne solde, type de compte, historique achats."
            ),
        ),
        Tool(
            name="rechercher_produit",
            func=rechercher_produit,
            description="Recherche un produit par nom ou ID. Retourne prix HT, TVA, prix TTC, stock.",
        ),
        Tool(
            name="cours_action",
            func=obtenir_cours_action,
            description=(
                "Cours boursier RÉEL d'une action via yfinance. "
                "Entrée : symbole majuscule ex AAPL, MSFT, TSLA."
            ),
        ),
        Tool(
            name="cours_crypto",
            func=obtenir_cours_crypto,
            description="Cours d'une crypto. Entrée : symbole ex BTC, ETH, SOL.",
        ),
        StructuredTool.from_function(
            func=_tva,
            name="calculer_tva",
            description="Calcule TVA et prix TTC à partir d'un prix HT et d'un taux (%).",
        ),
        StructuredTool.from_function(
            func=_interets,
            name="calculer_interets",
            description="Intérêts composés : capital initial, taux annuel (%), durée en années.",
        ),
        StructuredTool.from_function(
            func=_marge,
            name="calculer_marge",
            description="Marge commerciale : prix de vente, coût d'achat.",
        ),
        StructuredTool.from_function(
            func=_mensualite,
            name="calculer_mensualite",
            description="Mensualité de prêt : capital, taux annuel (%), durée en mois.",
        ),
        StructuredTool.from_function(
            func=_devise,
            name="convertir_devise",
            description=(
                "Conversion de devises en temps réel (API Frankfurter). "
                "Ex: montant=100, devise_source='USD', devise_cible='EUR'."
            ),
        ),
        Tool(
            name="resumer_texte",
            func=resumer_texte,
            description="Résume un texte et donne des statistiques. Entrée : texte complet.",
        ),
        Tool(
            name="formater_rapport",
            func=formater_rapport,
            description="Formate en rapport. Entrée : Cle1:Val1|Cle2:Val2.",
        ),
        Tool(
            name="extraire_mots_cles",
            func=extraire_mots_cles,
            description="Extrait les mots-clés d'un texte. Entrée : texte complet.",
        ),
        StructuredTool.from_function(
            func=_recommander,
            name="recommander_produits",
            description=(
                "Recommandations produits filtrées par budget, catégorie et type de compte. "
                "Catégories acceptées : Informatique, Mobilier, Audio, Toutes. "
                "Types de compte : Standard, Premium, VIP."
            ),
        ),
        Tool(
            name="calculer_portefeuille",
            func=calculer_portefeuille,
            description=(
                "Calcule la valeur d'un portefeuille d'actions via yfinance. "
                "Entrée : SYMBOLE:QUANTITE séparés par '|' ex AAPL:10|MSFT:5. "
                "Retourne valeur de chaque ligne, total et variation du jour."
            ),
        ),
        python_repl,
    ]

    if os.getenv("TAVILY_API_KEY"):
        outils.append(
            TavilySearchResults(
                max_results=3,
                description=(
                    "Recherche web en temps réel pour répondre aux questions ouvertes : "
                    "actualités financières, informations sur une entreprise, cours récents "
                    "non couverts par les autres outils. Entrée : requête en langage naturel."
                ),
            )
        )

    return outils


tools = _build_tools()


def creer_agent():
    """Crée un agent LangChain avec mémoire conversationnelle (OpenAI tools)."""
    from langchain_openai import ChatOpenAI
    from langchain_classic.agents import AgentExecutor, create_openai_tools_agent
    from langchain_classic.memory import ConversationBufferMemory
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Tu es un assistant financier francophone. Utilise les outils disponibles "
                "pour répondre précisément. Appuie-toi sur l'historique pour les questions "
                "de suivi.",
            ),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]
    )

    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
    )

    agent = create_openai_tools_agent(llm=llm, tools=tools, prompt=prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )


def interroger_agent(agent, question: str):
    """Envoie une question à l'agent et affiche la réponse finale."""
    print(f"\n{'=' * 60}")
    print(f"Question : {question}")
    print("=" * 60)
    result = agent.invoke({"input": question})
    print(f"\nRéponse finale : {result['output']}")
    return result
