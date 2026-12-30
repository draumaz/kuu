import com.android.apksig.ApkVerifier;
import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;
import java.security.MessageDigest;
import java.util.HexFormat;

/** Stream one path per line, verify each Android 17 signer and print its certificate digest. */
class CheckSigners {
    public static void main(String[] args) throws Exception {
        var input = new BufferedReader(new InputStreamReader(System.in));
        var sha = MessageDigest.getInstance("SHA-256");
        for (String path; (path = input.readLine()) != null;) {
            var result = new ApkVerifier.Builder(new File(path))
                    .setMinCheckedPlatformVersion(37)
                    .setMaxCheckedPlatformVersion(37).build().verify();
            if (!result.isVerified() || result.getSignerCertificates().size() != 1) {
                throw new IllegalStateException(path + " " + result.getErrors());
            }
            var cert = result.getSignerCertificates().get(0);
            System.out.println(HexFormat.of().formatHex(sha.digest(cert.getEncoded())) + " " + path);
        }
    }
}
