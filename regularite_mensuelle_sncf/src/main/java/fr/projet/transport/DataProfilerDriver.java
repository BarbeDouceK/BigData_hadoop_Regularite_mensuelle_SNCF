package fr.projet.transport;

import java.io.IOException;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class DataProfilerDriver {
    static String filename = "unknown";

    public static void main(String[] args) throws IOException, InterruptedException, ClassNotFoundException {
        // Validation des arguments
        if (args.length != 2) {
            System.err.println("Usage: <input path> <input path> <output job1 path>");
            for (int i = 0; i < args.length; i++) {
                System.err.printf("args[%d] = %s%n", i, args[i]);
            }
            System.exit(-1);
        }

        Path inputPathRTU = new Path(args[0]);
        //Path inputPathTrips = new Path(args[1]);
        Path outputPathJob1 = new Path(args[1]);
        Path outputPathJob2 = new Path("/tmp/intermediate");

        job1(inputPathRTU, outputPathJob1);
        // AJOUTE DES LOGGERS

        System.exit(0);
    }

    private static void job1(Path input, Path output) throws IOException, InterruptedException, ClassNotFoundException {
        Configuration conf = new Configuration();
        Job job = new Job(conf);
        job.setJarByClass(DataProfilerDriver.class);
        job.setMapperClass(DataProfilerMapper.class);
        job.setCombinerClass(Reducer.class);
        job.setReducerClass(Reducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(RetardWritable.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(RetardWritable.class);

        //job.setOutputFormatClass(SequenceFileOutputFormat.class);

        FileInputFormat.addInputPath(job, input);
        FileOutputFormat.setOutputPath(job, output);

        output.getFileSystem(conf).delete(output, true);

        if (!job.waitForCompletion(true))
            System.exit(1);
    }
/**
    private static void job2(Path input, Path output) throws IOException, InterruptedException, ClassNotFoundException {
        Configuration conf = new Configuration();

        //Cache
        Path cachePath = new Path("/cache/risk_months.txt");

        Job job = new Job(conf, "Final calcul and partition");

        //Cache
        job.addCacheFile(cachePath.toUri());

        job.setJarByClass(TimeSeriesDriver.class);
        job.setMapperClass(FinalCalcMapper.class);
        job.setPartitionerClass(YearPartitioner.class);
        job.setReducerClass(FinalReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(Text.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        job.setNumReduceTasks(3);

        job.setInputFormatClass(SequenceFileInputFormat.class);

        FileInputFormat.addInputPath(job, input);
        FileOutputFormat.setOutputPath(job, output);

        output.getFileSystem(conf).delete(output, true);

        if (!job.waitForCompletion(true))
            System.exit(1);
    }

    private static void job3(Path input, Path output) throws IOException, InterruptedException, ClassNotFoundException {
        Configuration conf = new Configuration();

        //Cache
        Path cachePath = new Path("/cache/risk_months.txt");

        Job job = new Job(conf, "Final calcul and partition");

        //Cache
        job.addCacheFile(cachePath.toUri());

        job.setJarByClass(TimeSeriesDriver.class);
        job.setMapperClass(FinalCalcMapper.class);
        job.setPartitionerClass(YearPartitioner.class);
        job.setReducerClass(FinalReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(Text.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        job.setNumReduceTasks(3);

        job.setInputFormatClass(SequenceFileInputFormat.class);

        FileInputFormat.addInputPath(job, input);
        FileOutputFormat.setOutputPath(job, output);

        output.getFileSystem(conf).delete(output, true);

        if (!job.waitForCompletion(true))
            System.exit(1);
    }**/
}
