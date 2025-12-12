package fr.projet.transport;

import java.io.IOException;
import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalTime;

import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Mapper;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class DataProfilerMapper extends Mapper<LongWritable, Text, Text, RetardWritable>{
    private static final Logger logger = LoggerFactory.getLogger(DataProfilerMapper.class);

    @Override
        protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {

            /**
             * A l'exécution (sans bug, enfin )
             * 
             * fr.projet.transport.CountersStatistiques
                EMPTY_REALTIME=3
                EMPTY_SCHEDTIME=2
                INVALID_DATE_FORMAT=1
                INVALID_TIME_FORMAT=15
                MALFORMED_RECORDS=27
                OK_RECORDS=603
                TOTAL_RECORDS=630
             */
    
            // Convertit le ligne de Text
            String line = value.toString();

            // TODO Genre récupoéré si fichiers trips.csv
            String[] data = line.split(",");

            //Gérer les en-têtes qui cassent tout !
            if(line.startsWith("trip_id")) return;

            context.getCounter(CountersStatistiques.TOTAL_RECORDS).increment(1);
            // Cas pour real_time_updates.csv

            // On aurais aimé vérifier si le line respecte bien profiling.properties.rtu.celss.types avec non pas STRING Mais localDate / LocalTime ? 
            if (data.length >= 5) {
                logger.info("Cas ou la ligne possède 5 ou plus éléments");
                try {
                    // Récupérer les morceaux du CSV
                    String tripId = data[0].trim();
                    String stopId = data[1].trim();
                    String schedTimeStr = data[2].trim();
                    String realTimeStr = data[3].trim();
                    String dateStr = data[4].trim();     

                    //Pour utiliser dans ce scope et ne pas déclarer dans un If
                    LocalTime realTime = LocalTime.now();
                    LocalTime schedTime = LocalTime.now();
                    LocalDate date = LocalDate.now();

                    if(tripId.length() == 0){
                        context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                        return;
                    }


                    // Cas particulier : Scheduled Time empty
                    if (schedTimeStr.length() == 0){
                        context.getCounter(CountersStatistiques.EMPTY_SCHEDTIME).increment(1);
                        context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                        return;
                    }

                    // Débuguer le 99:99:99 qui passe 
                    logger.info("schedTimeStr : {}", schedTimeStr);
                    logger.info("Data : {}", (Object) data);

                    boolean isValid = DateValidator.isValidTime(schedTimeStr);
                    logger.info("DEBUG_TRACE - Résultat validation pour '{}' : {}", schedTimeStr, isValid);

                    if (DateValidator.isValidTime(schedTimeStr)){
                        try{
                            realTime = LocalTime.parse(schedTimeStr, DateValidator.TIME_FORMATTER);
                        } catch( Exception e) {
                            // TODO
                        }
                        
                    } else {
                        context.getCounter(CountersStatistiques.INVALID_TIME_FORMAT).increment(1);
                        context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                        // 3. LOG CRITIQUE : On veut voir si on passe ici pour le 99:99:99
                        logger.warn("REJETÉ - Format invalide détecté : '{}'", schedTimeStr);
                        return;
                    }

                    
                    // Cas particulier : Real Time empty
                    if (realTimeStr.length() == 0){
                        context.getCounter(CountersStatistiques.EMPTY_REALTIME).increment(1);
                        context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                        return;
                    }

                    // Débuguer le 99:99:99 qui passe 
                    // Ptdr faut caser la variable dans la String avec {}
                    logger.info("realTimeStr : {}", realTimeStr);
                    logger.info("Data : {}", (Object) data);

                    if (DateValidator.isValidTime(realTimeStr)){
                        try{
                            realTime = LocalTime.parse(realTimeStr, DateValidator.TIME_FORMATTER);
                        } catch (Exception e){

                        }
                    } else {
                        context.getCounter(CountersStatistiques.INVALID_TIME_FORMAT).increment(1);
                        context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                        // 3. LOG CRITIQUE : On veut voir si on passe ici pour le 99:99:99
                        logger.warn("REJETÉ - Format invalide détecté : '{}'", realTimeStr);
                        return;
                    }
                    
                    
                    String schedHour = String.format("0%s", schedTime.getHour());

                    //On préférera utiliser l'heure prévue (et pourquoi donc ? ehhe)
                    String realHour = String.format("0%s", realTime.getHour());
               
                    
                    if (DateValidator.isValidDate(dateStr)){
                        try{
                            date = LocalDate.parse(dateStr, DateValidator.TIME_FORMATTER);
                        } catch (Exception e){

                        }
                    } else {
                        context.getCounter(CountersStatistiques.INVALID_DATE_FORMAT).increment(1);
                        context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                        // 3. LOG CRITIQUE : On veut voir si on passe ici pour le 99:99:99
                        logger.warn("REJETÉ - Format invalide détecté : '{}'", realTimeStr);
                        return;
                    }


                    // Calcul du retard
                    Duration retard = Duration.between(schedTime,realTime);
                    // Le Writable comporte un Long
                    RetardWritable delayW = new RetardWritable(schedHour, retard.getSeconds());

                    // J'écris Clé Valeur et je compte + 1 record Valide
                    context.write(new Text(tripId), delayW);
                    context.getCounter(CountersStatistiques.OK_RECORDS).increment(1);
                } catch (NumberFormatException e) {
                    context.getCounter("SNCF Delays France", "Bad Records ?").increment(1);
                }
            } else {
                // Gestion des lignes mal formées (Optionnel mais recommandé)
                context.getCounter(CountersStatistiques.MALFORMED_RECORDS).increment(1);
                return;
            }

            // On devrait gérer les autres cas introduits par nos scripts de malversion. 
            // Cas ou trip.id incorrect
            // Cas ou route.id incorrect

        }

}
