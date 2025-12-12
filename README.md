# GROUPE
- PIRRAKU Chayanne
- LOUERAT Baptiste

# DataProfiler - exo de cours
- Création de notre Writable
  - time : String
  - retardSecondes : Long
- Construction du Mapper
  - write les bon champs
    - key : tripId
    - value : RetardWritable
  - Sécurité pour chaque champ
    - J'aurais pu functionnaliser/factoriser le code un peu mieux que ça 
- Driver
  - Utilise bien les bon args[]
  - Appelle le Reducer de base

- Contrôle des données
  - Ajouts des compteurs
  - lignes sautés ignorées par le mapper

- Build + Packetage + déploiement de notre fat jar sur hdfs hadoop-runner
- [root@hadoop-runner /]# hadoop jar /programs/regularite_mensuelle_sncf-1.0-jar-with-dependencies.jar /dataprofiler/real_time_updates_with_malformed_records.csv /dataprofiler/output
- [root@hadoop-runner /]# hdfs dfs -cat /dataprofiler/output/part-r-00000
- Hé la je vois bien que les résultats sont pas vraiment comme je les attendais :'()
- TODO : Revoir ça


## Chaîne de Traitement des Retards

### Pré-requis
- Java 17
- Maven
- Hadoop client (core-site.xml / hdfs-site.xml accessibles ou via HADOOP_CONF_DIR)

### Construction
```bash
mvn clean package
```

### Données simulées (exemple)
- `trips.csv` : `trip_id,route_id,other`
- `real_time_updates.csv` : `trip_id,scheduled_time,actual_time`
  - format horaire attendu : `HH:mm:ss` | `String`

### Exécution
```bash
hadoop jar target/hadoop-delay-analysis-1.0-SNAPSHOT.jar \
  com.tp.hadoop.DataProfilerDriver \
  /data/trips.csv \
  /data/real_time_updates.csv \
  /tmp/job1 \
  /tmp/job2 \
  /output/
```

### Jobs
1. Job1 (SequenceFile) : calcule le retard par trip (`DelayWritable`).
2. Job2 (Reduce-side join + agrégation) : joint `trips.csv` et retards, agrège par `route_id` (`AggregateWritable`).
3. Job3 (tri secondaire) : calcule le retard moyen, trie décroissant via `JoinSortKeyWritable`.

