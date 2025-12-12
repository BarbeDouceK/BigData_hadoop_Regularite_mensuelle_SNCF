package fr.projet.transport;

import java.io.DataInput;
import java.io.DataOutput;
import java.io.IOException;

import org.apache.hadoop.io.Writable;

/**
 * Représente un retard calculé : heure (string) et retard en secondes.
 */
public class RetardWritable implements Writable {

    private String time; // heure réelle  Quid de h prévue ?
    private long retardSecondes;

    public RetardWritable() {
    }

    public RetardWritable(String time, long retardSecondes) {
        this.time = time;
        this.retardSecondes = retardSecondes;
    }

    public String getTime() {
        return time;
    }

    public long getretardSecondes() {
        return retardSecondes;
    }

    @Override
    public void write(DataOutput out) throws IOException {
        out.writeUTF(time == null ? "" : time);
        out.writeLong(retardSecondes);
    }

    @Override
    public void readFields(DataInput in) throws IOException {
        this.time = in.readUTF();
        this.retardSecondes = in.readLong();
    }

    @Override
    public String toString() {
        return time + "|" + retardSecondes;
    }
}

