import com.android.apksig.*;
import java.io.*; import java.nio.file.*; import java.security.*; import java.security.cert.X509Certificate; import java.util.*;
/** Sign.java keystore passwordFile in.apk out.apk : signs, then verifies the result */
public class Sign {
    public static void main(String[] a) throws Exception {
        char[] pw = new String(Files.readAllBytes(Paths.get(a[1]))).trim().toCharArray();
        KeyStore ks = KeyStore.getInstance("PKCS12"); try (InputStream in = new FileInputStream(a[0])) { ks.load(in, pw); }
        ApkSigner.SignerConfig c = new ApkSigner.SignerConfig.Builder("app", (PrivateKey) ks.getKey("app", pw), List.of((X509Certificate) ks.getCertificate("app"))).build();
        new ApkSigner.Builder(List.of(c)).setInputApk(new File(a[2])).setOutputApk(new File(a[3])).setMinSdkVersion(26).setV1SigningEnabled(false).setV2SigningEnabled(true).setV3SigningEnabled(true).build().sign();
        ApkVerifier.Result r = new ApkVerifier.Builder(new File(a[3])).setMinCheckedPlatformVersion(26).build().verify();
        System.out.println("signature valid: " + r.isVerified() + ", v2 " + r.isVerifiedUsingV2Scheme() + ", v3 " + r.isVerifiedUsingV3Scheme());
        for (Object e : r.getErrors()) System.out.println(e);
        if (!r.isVerified()) System.exit(1);
    }
}
