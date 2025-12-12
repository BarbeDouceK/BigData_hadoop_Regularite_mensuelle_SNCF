# GROUPE
- PIRRAKU Chayanne
- LOUERAT Baptiste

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
  - format horaire attendu : `HH:mm:ss`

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

