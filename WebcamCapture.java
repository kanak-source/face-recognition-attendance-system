import com.github.sarxos.webcam.Webcam;
import javax.imageio.ImageIO;
import java.io.File;
import java.io.IOException;
import java.awt.image.BufferedImage;

public class WebcamCapture {

    public static void main(String[] args) throws IOException {

        Webcam webcam = Webcam.getDefault();
        webcam.open();

        BufferedImage image = webcam.getImage();

        ImageIO.write(image, "PNG", new File("capture.png"));

        System.out.println("Image Captured!");

        webcam.close();
    }
}