import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
from unidecode import unidecode
import re
from nltk.stem import SnowballStemmer
from wordcloud import WordCloud
from PIL import Image

# Charger les données
data = pd.read_csv('C:/DU SORBONNE/Datamanagement/Projet Data/bankdataset.csv', sep=';')

# Grouper et préparer les données
df = data.groupby(['Date', 'Domain', 'Location']).agg({'Value': 'sum', 'Transaction_count': 'sum'}).reset_index()
df['Date'] = pd.to_datetime(df['Date'], format='%d/%m/%Y')
df['Mois'] = df['Date'].dt.month
df['Valeur moyenne par transaction'] = df['Value'] / df['Transaction_count']

# Informations générales sur les données
origine = "Les données utilisées dans cette application proviennent de Kaggle. Vous pouvez consulter et télécharger le jeu de données via le lien suivant : [Accéder au dataset sur Kaggle](https://www.kaggle.com/datasets/ksabishek/massive-bank-dataset-1-million-rows)."
description_variables = {
    "Date": "Date de la transaction",
    "Domain": "Domaine d'activité",
    "Location": "Emplacement géographique",
    "Value": "Valeur totale des transactions ",
    "Transaction_count": "Nombre total de transactions",
    "Mois": "mois de la transaction extrait à partir de la Date",
    "Valeur moyenne par transaction": "Valeur moyenne d'une transaction (calculée)"
}

# Configuration de la page Streamlit
st.set_page_config(page_title="Dashboard Transactions", layout="wide")

# Titre principal
st.title("Dashboard interactif des transactions")

# Barre latérale pour la navigation
menu = st.sidebar.radio("Choisissez une section :", ["Accueil", "Visualisations", "Corrélations"])

if menu == "Accueil":
    st.header("Description des données")
    
    # Origine des données
    st.markdown(f"**Origine des données :** {origine}")
    
    # Description des variables
    st.write("**Description des variables :**")
    description_df = pd.DataFrame(list(description_variables.items()), columns=["Variable", "Description"])
    st.dataframe(description_df)
    
    # Présentation des nouvelles variables
    st.write("### Nouvelles variables créées")
    st.write("""
    Deux nouvelles variables ont été ajoutées au dataset pour enrichir l'analyse :
    - **Mois** : Représente le mois extrait de la colonne 'Date' pour faciliter les analyses temporelles.
    - **Valeur moyenne par transaction** : Correspond à la valeur totale divisée par le nombre de transactions, permettant d'évaluer l'efficacité des transactions.
    """)
    
    # Informations générales
    st.write("**Informations générales :**")
    st.write(f"- **Nombre d'observations** : {df.shape[0]}")
    st.write(f"- **Nombre de variables** : {df.shape[1]}")

    # Valeurs manquantes avec correspondance des noms
    st.write("**Valeurs manquantes par variable :**")
    #st.table(df.isna().sum())
    missing_values = df.isna().sum().reset_index()  # Convertir en DataFrame
    missing_values.columns = ['Variable', 'Valeurs manquantes']
    st.dataframe(missing_values)

    
    st.write("### Filtres dynamiques")
    mois_filtre = st.multiselect("Sélectionnez un ou plusieurs mois :", options=sorted(df['Mois'].unique()))
    emplacement_filtre = st.multiselect("Sélectionnez un ou plusieurs emplacements :", options=sorted(df['Location'].unique()))

    df_filtered = df.copy()
    if mois_filtre:
        df_filtered = df_filtered[df_filtered['Mois'].isin(mois_filtre)]
    if emplacement_filtre:
        df_filtered = df_filtered[df_filtered['Location'].isin(emplacement_filtre)]

    st.write("### Données filtrées")
    st.dataframe(df_filtered, height=400)

    st.write("### Statistiques descriptives")
    st.write(df.describe())


elif menu == "Visualisations":
    st.header("Visualisations interactives")
    
    st.subheader("Evolution de la valeur moyenne des transactions par Domain")
    figu = px.bar(df, x="Domain", y="Valeur moyenne par transaction", color="Domain",
            animation_frame="Mois", animation_group="Domain", range_y=[0,1000], color_discrete_sequence=px.colors.qualitative.Set1)
    st.plotly_chart(figu)

    # --- Graphique 1 : Répartition des valeurs par ville ---
    mois_filtre = st.sidebar.selectbox("Sélectionnez un mois (Répartition par ville) :", sorted(df['Mois'].unique()))
    df_filtered_ville = df[df['Mois'] == mois_filtre]

    # Filtrer les villes avec une valeur totale supérieure à 1B
    df_filtered_ville = df_filtered_ville.groupby('Location')['Value'].sum().reset_index()
    df_filtered_ville = df_filtered_ville[df_filtered_ville['Value'] > 1e9]
    #df_filtered_ville = df_filtered_ville.nlargest(10, 'Value')
    # Création du graphique
    st.subheader(f"Répartition des transactions au mois {mois_filtre}")
    fig_ville = px.bar(
        df_filtered_ville,
        x='Location',
        y='Value',
        text='Value',
        color='Location',
        title=f"Répartition des valeurs des transactions par ville (Villes avec > 1B)"
    )
    # Ajuster la mise en page
    fig_ville.update_layout(
        xaxis=dict(tickangle=-45),  # Rotation des étiquettes
        uniformtext_minsize=5,
        xaxis_title="Villes",
        yaxis_title="Valeur Totale des Transactions",
    )
    fig_ville.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    # Afficher le graphique
    st.plotly_chart(fig_ville)

    # --- Graphiques 2 et 3 : Avec filtre sur la ville ---
    st.sidebar.write("----")
    emplacement_filtre = st.sidebar.selectbox("Sélectionnez un emplacement (Pour les autres graphes) :", sorted(df['Location'].unique()))

    # Filtrer pour la ville sélectionnée
    df_filtered_autres = df[df['Location'] == emplacement_filtre]

    # Graphique 2 : Répartition par domaine
    st.subheader(f"Répartition des transactions pour {emplacement_filtre} au mois {mois_filtre}")
    fig_domaine = px.bar(
        df_filtered_autres,
        x='Domain',
        y='Value',
        title=f"Répartition des valeurs des transactions par domaine"
    )
    #fig_domaine.update_yaxes(range=[0, 2.5e9])
    st.plotly_chart(fig_domaine)

    # Graphique 3 : Évolution des transactions dans le temps
    # Suppression des doublons dans la colonne 'Date'
    df_filtered = df_filtered_autres.drop_duplicates(subset='Date')

    # Assurez-vous que 'Date' est bien de type datetime
    df_filtered['Date'] = pd.to_datetime(df_filtered['Date'])

    # Tri des dates
    df_filtered = df_filtered.sort_values(by='Date')

    # Interpolation pour lisser la courbe
    df_filtered.set_index('Date', inplace=True)
    df_interpolated = df_filtered.resample('D').interpolate(method='linear').reset_index()


    # Création de la courbe
    st.subheader(f"Évolution des transactions pour {emplacement_filtre}")
    fig = px.line(
        df_interpolated, 
        x='Date', 
        y='Value', 
        title="Évolution des valeurs des transactions dans le temps")
        
    fig.update_yaxes(tickformat=".2e")  # Ajustement de l'unité des ordonnées
    st.plotly_chart(fig)

    # Graphique 4 : Répartition du nombre de transactions par domaine
    st.subheader(f"Répartition du nombre de transactions par domaine pour {emplacement_filtre} au mois {mois_filtre}")

    # Création du Pie Chart
    fig_pie = px.pie(
        df_filtered_autres,
        names='Domain',  # Colonnes à afficher comme étiquettes
        values='Transaction_count',  # Nombre de transactions comme valeurs
        title=f"Répartition du nombre de transactions"
    )
    fig_pie.update_traces(hoverinfo='label+percent', textfont_size=10,
                  textinfo='label+percent', pull=[0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1],
                  marker=dict(line=dict(color='black', width=2)))
    st.plotly_chart(fig_pie)

    ### Article de presse et WordCloud
    article = ["""Le rôle du secteur bancaire a radicalement changé au cours des deux dernières décennies.""",
    """Il a subi une transformation sans précédent auparavant, s’adaptant aux nouvelles technologies et aux 
    produits de normes mondiales et devenant une partie du système financier international.""",
    """On peut voir et se rendre compte que les principales innovations technologiques et de produits ont eu 
    lieu au cours des deux dernières décennies en Inde, promouvant divers programmes, de nouvelles technologies 
    et ainsi de suite.""",
    """L’entrée d’acteurs étrangers et privés en Inde après la libéralisation, la privatisation et la mondialisation 
    en 1991, a rendu cette industrie extrêmement compétitive par nature.""",
    """Même aujourd’hui, le secteur bancaire est l’un des secteurs à la croissance la plus rapide de l’économie 
    indienne.""",
    """Au cours des 20 dernières années, le système bancaire indien a été témoin d’innovations financières majeures 
    dans le but de faire passer les services bancaires de la banque de classe à la banque de masse.""",
    """Les innovations notables qui ont eu lieu dans le secteur bancaire de l’Inde sont l’introduction de CBS, CTS, 
    ECS, RTGS, EFT, NEFT, ATM, les cartes de débit et de crédit, la banque en ligne, la banque mobile, etc.""",
    """Bien que l’argent liquide reste le mode de paiement le plus dominant dans les banques indiennes, les progrès 
    technologiques ont amélioré le rapport entre les systèmes de paiement en espèces et sur papier et les paiements 
    sans numéraire et électroniques.""",
    """Les différents modes de paiement non monétaires sont la carte de débit, la carte de crédit, l’ECS (débit 
    et crédit), CTS, EFT/NEFT et RTGS. Cette étude porte sur les innovations technologiques qui ont lieu dans le 
    secteur bancaire indien et sur la façon dont elles ont conduit à la tendance changeante des paiements en espèces 
    vers les paiements sans numéraire pour un service client facile, efficace et plus rapide."""]

    #Nettoyage
    article =  [str(doc) if type(doc)!=str else doc for doc in article ] #verifie le type str
    article = [doc.lower() for doc in article]                           #passage en minucule
    article = [unidecode(doc) for doc in article]                        #suppression des accents
    article = [re.sub(r"[^a-z]+", ' ', doc) for doc in article]          #suppression des caractères spéciaux

    stemmer = SnowballStemmer('french') # Initialisation du stemmer en français
    article = [" ".join([stemmer.stem(word) for word in doc.split()]) for doc in article] #stemmatisation des docs


    stopWords = ['a', 'abord', 'absolument', 'afin', 'ah', 'ai', 'aie', 'ailleurs', 'ainsi', 'ait', 'allaient', 'allo', 'allons', 
                'allô', 'alors', 'anterieur', 'anterieure', 'anterieures', 'apres', 'après', 'as', 'assez', 'attendu', 'au', 
                'aucun', 'aucune', 'aujourd', "aujourd'hui", 'aupres', 'auquel', 'aura', 'auraient', 'aurait', 'auront', 'aussi', 
                'autre', 'autrefois', 'autrement', 'autres', 'autrui', 'aux', 'auxquelles', 'auxquels', 'avaient', 'avais', 'avait', 
                'avant', 'avec', 'avoir', 'avons', 'ayant', 'bah', 'bas', 'basee', 'bat', 'beau', 'beaucoup', 'bien', 'bigre', 'boum', 
                'bravo', 'brrr', "c'", 'car', 'ce', 'ceci', 'cela', 'celle', 'celle-ci', 'celle-là', 'celles', 'celles-ci', 'celles-là', 
                'celui', 'celui-ci', 'celui-là', 'cent', 'cependant', 'certain', 'certaine', 'certaines', 'certains', 'certes', 'ces', 
                'cet', 'cette', 'ceux', 'ceux-ci', 'ceux-là', 'chacun', 'chacune', 'chaque', 'cher', 'chers', 'chez', 'chiche', 'chut', 
                'chère', 'chères', 'ci', 'cinq', 'cinquantaine', 'cinquante', 'cinquantième', 'cinquième', 'clac', 'clic', 'combien', 
                'comme', 'comment', 'comparable', 'comparables', 'compris', 'concernant', 'contre', 'couic', 'crac', 'c’', "d'", 'da', 
                'dans', 'de', 'debout', 'dedans', 'dehors', 'deja', 'delà', 'depuis', 'dernier', 'derniere', 'derriere', 'derrière', 
                'des', 'desormais', 'desquelles', 'desquels', 'dessous', 'dessus', 'deux', 'deuxième', 'deuxièmement', 'devant', 'devers', 
                'devra', 'different', 'differentes', 'differents', 'différent', 'différente', 'différentes', 'différents', 'dire', 
                'directe', 'directement', 'dit', 'dite', 'dits', 'divers', 'diverse', 'diverses', 'dix', 'dix-huit', 'dix-neuf', 
                'dix-sept', 'dixième', 'doit', 'doivent', 'donc', 'dont', 'douze', 'douzième', 'dring', 'du', 'duquel', 'durant', 'dès', 
                'désormais', 'd’', 'effet', 'egale', 'egalement', 'egales', 'eh', 'elle', 'elle-même', 'elles', 'elles-mêmes', 'en', 
                'encore', 'enfin', 'entre', 'envers', 'environ', 'es', 'est', 'et', 'etaient', 'etais', 'etait', 'etant', 'etc', 'etre', 
                'eu', 'euh', 'eux', 'eux-mêmes', 'exactement', 'excepté', 'extenso', 'exterieur', 'fais', 'faisaient', 'faisant', 'fait', 
                'façon', 'feront', 'fi', 'flac', 'floc', 'font', 'gens', 'ha', 'hein', 'hem', 'hep', 'hi', 'ho', 'holà', 'hop', 'hormis', 
                'hors', 'hou', 'houp', 'hue', 'hui', 'huit', 'huitième', 'hum', 'hurrah', 'hé', 'hélas', 'i', 'il', 'ils', 'importe', 
                "j'", 'je', 'jusqu', 'jusque', 'juste', 'j’', "l'", 'la', 'laisser', 'laquelle', 'las', 'le', 'lequel', 'les', 
                'lesquelles', 'lesquels', 'leur', 'leurs', 'longtemps', 'lors', 'lorsque', 'lui', 'lui-meme', 'lui-même', 'là', 'lès', 'l’', 
                "m'", 'ma', 'maint', 'maintenant', 'mais', 'malgre', 'malgré', 'maximale', 'me', 'meme', 'memes', 'merci', 'mes', 'mien', 'mienne', 
                'miennes', 'miens', 'mille', 'mince', 'minimale', 'moi', 'moi-meme', 'moi-même', 'moindres', 'moins', 'mon', 
                'moyennant', 'même', 'mêmes', 'm’', "n'", 'na', 'naturel', 'naturelle', 'naturelles', 'ne', 'neanmoins', 'necessaire', 
                'necessairement', 'neuf', 'neuvième', 'ni', 'nombreuses', 'nombreux', 'non', 'nos', 'notamment', 'notre', 'nous', 'nous-mêmes', 
                'nouveau', 'nul', 'néanmoins', 'nôtre', 'nôtres', 'n’', 'o', 'oh', 'ohé', 'ollé', 'olé', 'on', 'ont', 'onze', 'onzième', 'ore', 
                'ou', 'ouf', 'ouias', 'oust', 'ouste', 'outre', 'ouvert', 'ouverte', 'ouverts', 'où', 'paf', 'pan', 'par', 'parce', 'parfois', 
                'parle', 'parlent', 'parler', 'parmi', 'parseme', 'partant', 'particulier', 'particulière', 'particulièrement', 'pas', 'passé', 
                'pendant', 'pense', 'permet', 'personne', 'peu', 'peut', 'peuvent', 'peux', 'pff', 'pfft', 'pfut', 'pif', 'pire', 'plein', 'plouf', 
                'plus', 'plusieurs', 'plutôt', 'possessif', 'possessifs', 'possible', 'possibles', 'pouah', 'pour', 'pourquoi', 'pourrais', 'pourrait', 
                'pouvait', 'prealable', 'precisement', 'premier', 'première', 'premièrement', 'pres', 'probable', 'probante', 'procedant', 'proche', 
                'près', 'psitt', 'pu', 'puis', 'puisque', 'pur', 'pure', "qu'", 'quand', 'quant', 'quant-à-soi', 'quanta', 'quarante', 'quatorze', 
                'quatre', 'quatre-vingt', 'quatrième', 'quatrièmement', 'que', 'quel', 'quelconque', 'quelle', 'quelles', "quelqu'un", 'quelque', 
                'quelques', 'quels', 'qui', 'quiconque', 'quinze', 'quoi', 'quoique', 'qu’', 'rare', 'rarement', 'rares', 'relative', 'relativement', 
                'remarquable', 'rend', 'rendre', 'restant', 'reste', 'restent', 'restrictif', 'retour', 'revoici', 'revoilà', 'rien', "s'", 'sa', 
                'sacrebleu', 'sait', 'sans', 'sapristi', 'sauf', 'se', 'sein', 'seize', 'selon', 'semblable', 'semblaient', 'semble', 'semblent', 
                'sent', 'sept', 'septième', 'sera', 'seraient', 'serait', 'seront', 'ses', 'seul', 'seule', 'seulement', 'si', 'sien', 'sienne', 
                'siennes', 'siens', 'sinon', 'six', 'sixième', 'soi', 'soi-même', 'soit', 'soixante', 'son', 'sont', 'sous', 'souvent', 'specifique', 
                'specifiques', 'speculatif', 'stop', 'strictement', 'subtiles', 'suffisant', 'suffisante', 'suffit', 'suis', 'suit', 'suivant', 
                'suivante', 'suivantes', 'suivants', 'suivre', 'superpose', 'sur', 'surtout', 's’', "t'", 'ta', 'tac', 'tant', 'tardive', 'te', 
                'tel', 'telle', 'tellement', 'telles', 'tels', 'tenant', 'tend', 'tenir', 'tente', 'tes', 'tic', 'tien', 'tienne', 'tiennes', 
                'tiens', 'toc', 'toi', 'toi-même', 'ton', 'touchant', 'toujours', 'tous', 'tout', 'toute', 'toutefois', 'toutes', 'treize', 'trente', 
                'tres', 'trois', 'troisième', 'troisièmement', 'trop', 'très', 'tsoin', 'tsouin', 'tu', 'té', 't’', 'un', 'une', 'unes', 
                'uniformement', 'unique', 'uniques', 'uns', 'va', 'vais', 'vas', 'vers', 'via', 'vif', 'vifs', 'vingt', 'vivat', 'vive', 'vives', 
                'vlan', 'voici', 'voilà', 'vont', 'vos', 'votre', 'vous', 'vous-mêmes', 'vu', 'vé', 'vôtre', 'vôtres', 'zut', 'à', 'â', 'ça', 'ès', 
                'étaient', 'étais', 'était', 'étant', 'été', 'être', 'ô', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 
                'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', 'qu']

    stopWords = [unidecode(sw) for sw in stopWords]
    article = [' '.join([word for word in doc.split() if word not in stopWords]) for doc in article] #suppresion des sw

    #WordCloud
    texte = ' '.join(article)
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(texte)
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig("wordcloud.png", bbox_inches='tight')
    st.image("wordcloud.png", caption="WordCloud", use_column_width=True)

elif menu == "Corrélations":
    st.header("Analyse des corrélations")
    
    st.subheader("Distribution des valeurs des transactions")
    fig = px.histogram(
        df, 
        x='Value', 
        nbins=50, 
        title="Distribution des valeurs des transactions", 
        marginal="box", 
        template="plotly"
    )
    fig.update_xaxes(title="Valeur des transactions")
    fig.update_yaxes(title="Nombre de transactions", tickformat=".2e")
    st.plotly_chart(fig)


    