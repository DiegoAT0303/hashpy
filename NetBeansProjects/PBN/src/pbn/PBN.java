
package pbn;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.awt.Desktop;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.IOException;

public class PBN {

    public static void main(String[] args) {
        String nombreArchivo = "/home/diego03/NetBeansProjects/PBN/src/pbn/P1ASM.asm";

        try {
            File archivo = new File(nombreArchivo);

            if (archivo.exists()) {
                Desktop.getDesktop().open(archivo);

                // Ahora leemos e identificamos las líneas del archivo
                BufferedReader br = new BufferedReader(new FileReader(archivo));
                String linea;

                boolean mostrarTitulo = true;

                String etiquetaActual = "";
                String codopActual = "";
                String operandoActual = "";

                while ((linea = br.readLine()) != null) {
                    Pattern comentarioPattern = Pattern.compile("^\\s*;(.*)$");
                    Pattern codigoPattern = Pattern.compile("^(.*?)(?::?\\s*([A-Z\\.]+)(?:\\s+(.*))?)?$");

                    Matcher comentarioMatcher = comentarioPattern.matcher(linea);
                    Matcher codigoMatcher = codigoPattern.matcher(linea);

                    if (comentarioMatcher.find()) {
                        // No mostrar comentarios
                    } else if (codigoMatcher.find()) {
                        String etiqueta = codigoMatcher.group(1).trim();
                        String codop = codigoMatcher.group(2);
                        String operando = codigoMatcher.group(3);

                        if (mostrarTitulo) {
                            System.out.println(String.format("%-15s %-15s %-15s", "ETIQUETA", "CODOP", "OPERANDO"));
                            mostrarTitulo = false;
                        }

                        if (etiqueta != null && !etiqueta.isEmpty()) {
                            etiquetaActual = etiqueta;
                        }

                        if (codop != null && !codop.isEmpty()) {
                            codopActual = codop;
                        }

                        if (operando != null && !operando.isEmpty()) {
                            operandoActual = operando;
                        }

                        System.out.println(String.format("%-15s %-15s %-15s", etiquetaActual, codopActual, operandoActual));

                        // Restablecer etiquetaActual y operandoActual para que no se repitan
                        etiquetaActual = "";
                        operandoActual = "";
                    } else {
                        // No mostrar líneas no identificadas
                    }
                }
                br.close();
            } else {
                System.out.println("El archivo no existe.");
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
