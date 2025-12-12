# Sujet de projet Big Data

<fabrice.mourlin@wanadoo.fr>

[1. Sujet1 : Big Data : Analyse des Retards du Réseau de Transport](#head1)  
[2. Sujet2 : Analyse des Tendances d'Achats Publics (France)](#head2)  
[3. Sujet3 : Analyse de la Sévérité des Accidents de la Route par Département (Map-Side Join)](#head2)  

Pour chacun de ces sujet il est attendu un README.md avec les information du participant, la présentation des différentes commandes utiles pour l'emploi du projet résutlat.

---

## <a name="head1">1. Sujet1 : Big Data : Analyse des Retards du Réseau de Transport</a>

### 1.1. Objectif du Projet

L'objectif est de traiter un jeu de données public (souvent disponible pour les villes) concernant les **départs réels et planifiés des bus ou des trains** afin d'identifier les lignes les moins performantes (les plus en retard) et de ventiler ces retards par heure de pointe et par ligne.

### 1.2. Jeu de Données (Hypothétique/Réel)

On imagine deux fichiers CSV principaux :

1.  **`trips.csv` (Informations sur la ligne)**:
    * `trip_id` (ID de la course)
    * `route_id` (ID de la ligne : ex. Ligne 1, Ligne A)
    * `trip_name` (Nom de la course)

2.  **`real_time_updates.csv` (Statut en temps réel)**:
    * `trip_id` (Clé de jointure avec `trips.csv`)
    * `stop_id` (ID de l'arrêt)
    * `scheduled_time` (Heure planifiée - Format `HH:MM:SS`)
    * `actual_time` (Heure réelle de passage - Format `HH:MM:SS`)
    * `date` (Date du jour - Format `YYYY-MM-DD`)

### 1.3. Chaîne de Traitement (3 Jobs MapReduce)

Ce projet nécessite l'enchaînement de 3 Jobs, où la sortie d'un Job sert d'entrée au suivant.

#### **Job 1 : Préparation & Calcul du Retard (Nettoyage & Différence)**

| Étape | Entrée | Logique (Mapper) | Sortie du Mapper/Reducer (Clé, Valeur) |
| :--- | :--- | :--- | :--- |
| **Mapper** | `real_time_updates.csv` | 1. **Nettoyage :** Filtrer les lignes si `actual_time` ou `scheduled_time` est manquant ou invalide. 2. **Calcul :** Calculer le **retard en secondes** : $Retard = ActualTime - ScheduledTime$. 3. **Format :** Extraire l'heure de la journée (ex: 08:00:00 -> 08). | `<trip_id>, <Heure, RetardSec>` |
| **Reducer** | Entrée groupée par `trip_id` | *Identity Reducer* (Optionnel) ou agrégation simple si plusieurs enregistrements par `trip_id`. | `<trip_id>, <Heure, RetardSec>` |
| **Sortie** | **`intermediate_delay_data`** (Format binaire `SequenceFile` pour efficacité, comme dans votre `TimeSeriesDriver.java`). |

#### **Job 2 : Jointure & Agrégation par Ligne (Jointure Côté Reducer)**

Ce Job réalise la jointure entre les retards calculés (Job 1) et les informations de ligne (`trips.csv`).

| Étape | Entrée | Logique (Mapper) | Sortie du Mapper |
| :--- | :--- | :--- | :--- |
| **Mapper A (Trips)** | `trips.csv` | Mappe l'ID de la course à l'ID de la ligne (ex: L1, L2). | `<trip_id>, <"Ligne":route_id>` |
| **Mapper B (Retards)** | `intermediate_delay_data` | Mappe l'ID de la course au retard calculé. | `<trip_id>, <"Retard":Heure, RetardSec>` |
| **Reducer** | Entrée groupée par `trip_id` | 1. **Jointure :** Retrouve le `route_id` pour chaque `trip_id`. 2. **Agrégation :** Émet une nouvelle clé : le `route_id` (Ligne). | `<route_id>, <TotalRetard, NombreCourses>` |
| **Sortie** | **`intermediate_route_aggr`** (Format binaire `SequenceFile`). |

#### **Job 3 : Tri Secondaire et Rapport Final (Classement)**

Ce Job utilise les techniques de tri secondaire que vous avez déjà explorées (voir `JoinSortKeyWritable.java` et `RegionGroupComparator.java`) pour classer les lignes.

| Étape | Entrée | Logique (Mapper) | Sortie du Mapper |
| :--- | :--- | :--- | :--- |
| **Mapper** | `intermediate_route_aggr` | 1. **Calcul :** Calcule le **retard moyen** par ligne. 2. **Clé Composée :** Crée une clé composée pour le tri : `<CléTriable(RetardMoyen), route_id>`. | `<CléTriable(RetardMoyen, route_id)>, <RetardMoyen>` |
| **Partitioner/Group.** | Le tri de la clé composée garantit que les lignes sont triées par retard moyen (descendant). |
| **Reducer** | Entrée triée | **Classement :** Émet le rapport final trié. | `<route_id>, <RetardMoyenSec>` |
| **Sortie** | **`final_report`** (Format texte, trié du plus gros retard au plus petit). |

### 1.4. Points Techniques Ambitieux

1.  **Enchaînement de Jobs (Driver)**: Utilisation correcte du `Driver` pour lancer séquentiellement les 3 Jobs (avec `waitForCompletion`).
2.  **Gestion des Fichiers Intermédiaires**: Utilisation du `SequenceFileInputFormat/SequenceFileOutputFormat` pour les Jobs 1 et 2 pour maximiser les performances.
3.  **Nettoyage/Parsing de Date/Heure (Job 1)**: Nécessite d'utiliser l'API Java `java.time` pour gérer et soustraire des objets `LocalTime` (ou similaires) et calculer la différence en secondes.
4.  **Jointure Côté Reducer (Job 2)**: Démonstration d'une jointure efficace entre deux jeux de données hétérogènes.
5.  **Tri Secondaire (Job 3)**: Implémentation d'une clé composée (comme votre `JoinSortKeyWritable`), d'un `Partitioner` et/ou d'un `WritableComparator` pour classer les résultats par Retard Moyen descendant.

Ce projet vous permet de réutiliser et d'approfondir toutes les techniques de MapReduce que vous avez apprises.

<div style="page-break-after: always;"></div>

## <a name="head2">2. Sujet2 : Analyse des Tendances d'Achats Publics (France)</a>

### 2.1. Objectif du Projet

L'objectif est d'analyser les données ouvertes des marchés publics français pour identifier les tendances d'achat (fréquence, montant total) par type d'acheteur et par nature de l'objet du marché (code CPV).

### 2.2. Jeu de Données

Le jeu de données sera le **[Répertoire des marchés publics](https://www.google.com/search?q=https://www.data.gouv.fr/fr/datasets/repertoire-des-marches-publics/)** (ou une source similaire sur data.gouv.fr si celui-ci évolue).

  * **Fichier :** Le plus souvent un CSV ou un JSON volumineux.
  * **Volumétrie :** Les fichiers annuels peuvent contenir plusieurs centaines de milliers, voire des millions, d'enregistrements.
  * **Champs clés (exemples) :**
      * `acheteur.id` (ID de l'acheteur public)
      * `acheteur.nom` (Nom de l'acheteur)
      * `lieuExecution.code` (Code géographique, ex: Code Postal)
      * `montant` (Montant du marché en euros)
      * `nature` (Nature de la prestation, ex: Travaux, Fournitures, Services)
      * `cpvs.code` (Codes de classification des objets de marché, **CPV** - *Common Procurement Vocabulary*).

### 2.3. Travail à Réaliser (MapReduce en 2 Jobs)

#### 2.3.1. Job 1 : Préparation et Consolidation par Type de Marché

Le but est de consolider les informations par le code CPV principal (souvent le plus pertinent).

  * **Mapper :**

      * Lire le fichier d'entrée (JSON/CSV). Si c'est du JSON, cela peut nécessiter l'utilisation d'une librairie JSON dans le Mapper.
      * **Filtrage :** Filtrer les enregistrements où le montant ou la nature est absente ou invalide.
      * **Parsing/Extraction :** Extraire le `montant` du marché, l'`acheteur.id`, et le **code CPV principal** (le code le plus court/général).
      * **Émission :** Émettre une clé composée ou simple pour l'agrégation.
          * *Clé :* `Text(CPV_PRINCIPAL)`
          * *Valeur :* `Writable(Montant, Nombre d'occurrences (1))`

  * **Reducer (et Combiner) :**

      * **Agrégation :** Calculer le **montant total** et le **nombre total** de marchés pour chaque `CPV_PRINCIPAL`.
      * **Émission Intermédiaire :** Écrire un format qui sera l'entrée du Job 2.
          * *Clé :* `Text(CPV_PRINCIPAL)`
          * *Valeur :* `Writable(MontantTotal, NombreTotal)` (Similaire à votre `MonthlyDataWritable`).

#### 2.3.2. Job 2 : Classification et Tri par Tendance

Le but est de classer les marchés agrégés par catégorie de montant total et d'effectuer un tri final.

  * **Mapper :**

      * Lire le résultat du Job 1.
      * **Classification :** Déterminer la **Catégorie de Montant** (par exemple : "Petit" si MontantTotal $< 100k€$, "Moyen" si $100k€ <$ MontantTotal $< 1M€$, "Grand" sinon).
      * **Émission :**
          * *Clé :* `Text(Catégorie de Montant)`
          * *Valeur :* `Text(CPV_PRINCIPAL + MontantTotal + NombreTotal)` (pour la sortie finale).

  * **Partitioner (Optionnel mais recommandé) :**

      * Utiliser la `Catégorie de Montant` (Petit, Moyen, Grand) pour s'assurer que tous les marchés d'une même catégorie sont traités par le même Reducer (similaire à votre `YearPartitioner`).

  * **Reducer :**

      * Le Reducer est appelé pour chaque `Catégorie de Montant`.
      * **Tri Secondaire :** Effectuer un **Tri Secondaire** sur le Montant Total (décroissant) ou la Fréquence (décroissante) pour classer les tendances au sein de chaque catégorie.
      * **Émission Finale :**
          * *Clé :* `Text(Catégorie de Montant)`
          * *Valeur :* `Text(CPV_PRINCIPAL, MontantTotal, NombreTotal)`

### 2.4. Points d'Expertise à Aborder

Ce projet introduit de nouveaux défis :

1.  **Gestion des Données Non-Textuelles :** Utiliser un format de données plus complexe que le simple CSV (potentiellement JSON).
2.  **Traitement des Codes CPV :** Nécessité de comprendre et d'extraire le code CPV principal (les CPV sont hiérarchiques, ex: `45000000-7` est plus général que `45230000-8`). L'extraction du préfixe peut être une bonne approche.
3.  **Classification/Segmentation :** Introduction d'une étape de classification métier (Catégorie de Montant) qui nécessite une logique conditionnelle dans le Mapper/Partitioner.
4.  **Tri Secondaire Sophistiqué :** Mise en œuvre d'un Tri Secondaire (via un `WritableComparable` et un `GroupingComparator`) pour classer les tendances par montant, même si le Partitioner regroupe par catégorie.

<div style="page-break-after: always;"></div>

## <a name="head3">3. Sujet3 : Analyse de la Sévérité des Accidents de la Route par Département (Map-Side Join)</a>

### 3.1. Objectif du Projet

Analyser le jeu de données national des accidents corporels de la circulation (BAAC) pour calculer la fréquence et la gravité des accidents **par Nom de Département**, en utilisant le **Cache Distribué** pour effectuer une jointure géographique efficace au niveau du Mapper.

### 3.2 Jeu de Données et Lien

Ce projet nécessite deux ensembles de données :

1.  **Grande Table (Fact Table) : Les Accidents**

      * **Nom :** Fichier des accidents corporels de la circulation (BAAC) - Fichier `caractéristiques`.
      * **Lien :** Généralement sur le portail [data.gouv.fr (BAAC)](https://www.google.com/search?q=https://www.data.gouv.fr/fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-baac/). (Chercher "BAAC caractéristiques" pour les fichiers annuels).
      * **Champs Clés :** `Num_Acc` (ID Accident), `code_insee` (Code INSEE de la commune, **clé de jointure**), `gravite` (Sévérité des blessures, donnée à agréger).

2.  **Petite Table (Dimension/Lookup Table) : Les Communes/Départements**

      * **Nom :** Référentiel des Codes Postaux et Communes de France (Fichier de l'INSEE).
      * **Lien :** Un fichier très stable sur [data.gouv.fr (Référentiel géographie)](https://www.data.gouv.fr/fr/datasets/code-officiel-geographique-cog/).
      * **Champs Clés :** `Code_Commune_INSEE` (**clé de jointure**), `Nom_Commune`, `Code_Département`, `Nom_Département`.

### 3.3. Travail à Réaliser (MapReduce avec Cache Distribué)

Ce projet se réalise en **un seul Job MapReduce**, le secret résidant dans la configuration et la logique du Mapper.

#### 3.3.1. Préparation (Configuration du Driver)

Le Driver (classe `Job`) est l'étape la plus critique pour le Cache Distribué.

  * **Action :** Le `Driver` doit ajouter le petit fichier de lookup au Cache Distribué avant de lancer le Job.
    ```java
    // Exemple dans la méthode main() du Driver
    Configuration conf = job.getConfiguration();

    // Chemin HDFS du fichier de lookup Communes.csv
    Path lookupPath = new Path("/lookup/communes.csv"); 

    // Ajoutez le fichier au Cache Distribué (le deuxième argument est la URI locale)
    // Le Mapper pourra y accéder via ce nom de fichier (ici "communes_lookup.csv")
    job.addCacheFile(lookupPath.toUri()); 
    ```

#### 3.3.2. Le Mapper (La Jointure)

Le Mapper exécute la jointure en mémoire.

  * **Méthode `setup()` :**

      * **Action :** Le Mapper **lit le petit fichier** (`communes.csv`) directement depuis le répertoire de travail local mis en place par le Cache Distribué.
      * **Structure :** Il charge les données dans une structure de recherche rapide (ex: `HashMap<String, String>` où `Clé = Code INSEE`, `Valeur = Nom Département`).
      * 
  * **Méthode `map()` :**

      * **Action :** Lit les enregistrements du **grand fichier Accidents** (Fact Table).
      * **Extraction :** Extrait le `code_insee` et la `gravite`.
      * **Jointure :** Utilise le `code_insee` comme clé pour rechercher instantanément le `Nom_Département` dans la `HashMap` chargée en mémoire.
      * **Traitement :** Applique le filtrage sur la sévérité (ex: gravité = "Accident mortel").
      * **Émission :** Émet le résultat pour l'agrégation.
          * *Clé :* `Text(Nom_Département)`
          * *Valeur :* `IntWritable(1)` (ou le poids de l'accident).

#### 3.3.3. Le Reducer (L'Agrégation)

Le Reducer est classique (WordCount-like).

  * **Action :** Agrège la `Valeur` (le nombre d'accidents) pour chaque `Clé` (`Nom_Département`).
  * **Émission Finale :** `Text(Nom_Département)`, `LongWritable(Nombre Total d'Accidents Sévères)`.

### 3.4. Points d'Expertise à Aborder

1.  **Implémentation du `setup()` du Mapper :** Maîtriser la lecture de fichiers locaux dans l'environnement MapReduce, y compris la gestion du chemin d'accès au fichier distribué.
2.  **Efficacité et Performance :** Justifier l'utilisation du Map-Side Join pour les données volumineuses (gain de temps considérable en évitant le *Shuffle* coûteux sur la clé de jointure).
3.  **Gestion des Fichiers (URI) :** Comprendre comment l'URL HDFS (`hdfs://...`) est convertie en chemin local sur les nœuds de calcul par l'API `addCacheFile`.
4.  **Complexité du Jeu de Données :** La lecture de ces fichiers (souvent des CSV avec des en-têtes, des guillemets, ou des séparateurs complexes) ajoute un niveau de difficulté dans le parsing des lignes.

<div style="page-break-after: always;"></div>

C'est une excellente approche. Avant de lancer des traitements complexes (comme votre jointure et tri secondaire), il est essentiel de s'assurer que les données sont bien structurées et accessibles par votre environnement Big Data.

Voici un exercice complet pour télécharger (ou construire) vos données et effectuer une vérification simple en utilisant votre environnement Hadoop.

-----

C'est une excellente approche pour valider la chaîne de traitement Big Data, de l'ingestion à la vérification des données.

Compte tenu de votre environnement de travail (Hadoop/MapReduce), l'exercice le plus pertinent est un **Job MapReduce d'Analyse de Profil de Données (Data Profiling)**.

Cet exercice va :

1.  **Construire** un jeu de données simple si aucun n'est disponible.
2.  **Utiliser Java** (MapReduce) pour lire, analyser et s'assurer de la nature des données.
3.  **Afficher le schéma et les statistiques** dans les logs et le rapport final du Job.

-----

## Exercice : Analyse de Profil de Données (Data Profiling)

### 1. Construction des Données Source (`transactions.csv`)

Pour ceux qui n'ont pas de données disponibles, il est nécesaire de créer ces données en fonction n'avons pas de site public défini, nous allons créer un fichier CSV simple.

Créez un fichier nommé `transactions.csv` avec le contenu suivant. Il simule des transactions avec un `ID de transaction`, un `Montant`, une `Catégorie`, et une `Date`.

```csv
TransactionID,Amount,Category,TransactionDate
T1001,45.99,Electronics,2025-12-01
T1002,120.50,Clothing,2025-12-01
T1003,5.00,Food,2025-12-02
T1004,88.25,Electronics,2025-12-02
T1005,10.00,Food,2025-12-03
T1006,500.00,Electronics,2025-12-03
MALFORMED_RECORD_1,Electronics,2025-12-04
T1007,25.99,Clothing,2025-12-04
```

**Note :** La ligne `MALFORMED_RECORD_1` est intentionnellement corrompue pour vérifier que notre MapReduce peut détecter les erreurs de format.

### 2. Implémentation du Job MapReduce (Java)

Nous allons créer un Job simple pour calculer :

  * Le nombre total d'enregistrements (valides et invalides).
  * Le nombre de champs dans les enregistrements valides (le schéma).
  * La somme totale des montants (champ `Amount`).

#### 2.1. Le Mapper : `DataProfilerMapper.java`

Le Mapper est l'endroit idéal pour la vérification de la structure et l'affichage du schéma.


#### 2.2. Le Reducer : `DataProfilerReducer.java`

Le Reducer agrège les comptes et les montants pour obtenir le total.


#### 2.3. Le Driver : `DataProfilerDriver.java`

Le Driver configure le Job.


### 3. Exécution et Vérification (Les Logs et Résultats)

#### Étape d'exécution (avec votre `hadoop-runner` Docker) :

1.  **Copier les données sur HDFS :**
    ```bash
    docker exec -it hadoop-runner bash -c "hdfs dfs -put /data/transactions.csv /user/hadoop/input/transactions.csv"
    ```
2.  **Lancer le Job (après avoir packagé votre code dans un `.jar`) :**
    ```bash
    docker exec -it hadoop-runner bash -c "hadoop jar /programs/your_profiler.jar com.tp.profiling.DataProfilerDriver /user/hadoop/input /user/hadoop/output_profiling"
    ```

#### Vérification du Schéma (dans les Logs du Job)

Le point clé de votre demande sera visible dans les logs de la console pendant l'exécution des Map Tasks :

```
...
16/09/20 10:30:00 INFO DataProfilerMapper: SCHEMA_HEADER_DETECTED: TransactionID,Amount,Category,TransactionDate
16/09/20 10:30:00 INFO DataProfilerMapper: SCHEMA_ANALYSIS: 4 champs attendus : [TransactionID (String), Amount (Float), Category (String), TransactionDate (String)]
...
16/09/20 10:30:00 ERROR DataProfilerMapper: MALFORMED_RECORD: Ligne ignorée, 3 champs trouvés, 4 attendus. Contenu: MALFORMED_RECORD_1,Electronics,2025-12-04
...
```

#### Vérification du Calcul Simple (Sortie et Compteurs)

**1. Sortie HDFS (`/user/hadoop/output_profiling/part-r-00000`) :**

Vous devriez obtenir :

  * **TOTAL\_AMOUNT** (somme des 6 montants valides)
  * **TOTAL\_RECORDS** (nombre d'enregistrements valides, soit 6)

| Clé | Valeur |
| :--- | :--- |
| TOTAL\_AMOUNT | 770.73 |
| TOTAL\_RECORDS | 6.0 |

**2. Compteurs Hadoop (Job Counters) :**

Le rapport de fin de Job affichera les compteurs que vous avez créés pour valider la qualité :

| Groupe de Compteur | Nom du Compteur | Valeur |
| :--- | :--- | :--- |
| DATA\_PROFILE\_STATS | HEADER\_LINE | 1 |
| DATA\_PROFILE\_STATS | MALFORMED\_RECORDS | 1 |
| DATA\_PROFILE\_STATS | INVALID\_AMOUNT\_FORMAT | 1 |
