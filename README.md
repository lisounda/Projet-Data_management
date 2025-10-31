# 🏦 Dashboard Interactif des Transactions Bancaires  

## 📊 Présentation générale  
Ce projet Streamlit propose un **dashboard interactif** permettant d’explorer et d’analyser un jeu de données bancaire de plus d’un million de lignes (issu de Kaggle).  
Il offre une visualisation dynamique des **valeurs de transactions**, **domaines d’activité**, **localisations** et **évolutions temporelles** des transactions.  

L’objectif est de fournir un outil intuitif pour :  
- comprendre les tendances de paiement,  
- identifier les zones à fort volume de transactions,  
- et analyser les corrélations entre différentes variables.  

---

## 🚀 Fonctionnalités principales  

### 🏠 Accueil
- Description complète du dataset et des variables.  
- Indicateurs clés : nombre d’observations, nombre de variables, valeurs manquantes.  
- Filtres dynamiques (par mois, par localisation).  
- Statistiques descriptives des données filtrées.  

### 📈 Visualisations
- **Barres animées** : évolution de la valeur moyenne des transactions par domaine et par mois.  
- **Comparaison géographique** : répartition des valeurs totales de transactions par ville (> 1 milliard).  
- **Détails par domaine et localisation** : graphiques interactifs (barres, lignes, camemberts).  
- **Évolution temporelle** : interpolation des transactions dans le temps.  
- **WordCloud** : représentation textuelle issue d’un article sur les innovations du secteur bancaire indien (traitement NLP : nettoyage, stemming, stopwords).  

### 🔍 Corrélations
- Histogrammes interactifs et boîtes à moustaches (`plotly`) pour visualiser la distribution des valeurs de transactions.  
- Analyse de la répartition et des corrélations entre variables clés.  

---

## 📂 Structure du projet  

```bash
Projet Data/
│
├── myenv/                    # Environnement virtuel local
├── bankdataset.csv           # Jeu de données utilisé
├── requirements.txt          # Dépendances Python
├── test.py                   # Script principal Streamlit
├── wordcloud.png             # Image générée par le module WordCloud
└── .ipynb_checkpoints/       # Sauvegardes automatiques VSCode / Jupyter
