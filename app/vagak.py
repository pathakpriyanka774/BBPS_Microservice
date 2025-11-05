
    # public static string DecryptString_BBPS(string encrString)
    # {
    #     string EncryptionKey = "761A4AC1DC4226818FE3BC41D5860049";
    #     CCACrypto ccaCrypto = new CCACrypto();
    #     string encResponse = ccaCrypto.Decrypt(encrString, EncryptionKey);
    #     NameValueCollection Params = new NameValueCollection();
    #     string[] segments = encResponse.Split('&');
    #     encrString = segments[0].ToString();
    #     encrString = encrString.Replace(" ", "+");
    #     int mod4 = encrString.Length % 4;
    #     if (mod4 > 0)
    #     {
    #         encrString += new string('=', 4 - mod4);
    #     }
    #     byte[] cipherBytes = Convert.FromBase64String(encrString);
    #     using (Aes encryptor = Aes.Create())
    #     {
    #         Rfc2898DeriveBytes pdb = new Rfc2898DeriveBytes(EncryptionKey, new byte[] { 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f });
    #         encryptor.Key = pdb.GetBytes(32);
    #         encryptor.IV = pdb.GetBytes(16);
    #         using (MemoryStream ms = new MemoryStream())
    #         {
    #             using (CryptoStream cs = new CryptoStream(ms, encryptor.CreateDecryptor(), CryptoStreamMode.Write))
    #             {
    #                 cs.Write(cipherBytes, 0, cipherBytes.Length);
    #                 cs.Close();
    #             }
    #             encrString = Encoding.Unicode.GetString(ms.ToArray());
    #         }
    #     }
    #     return encrString;
    # }

    # public static string EnryptString_BBPS(string strEncrypted)
    # {

    #     string EncryptionKey = "761A4AC1DC4226818FE3BC41D5860049";
    #     CCACrypto ccaCrypto = new CCACrypto();
    #     strEncrypted = ccaCrypto.Encrypt(strEncrypted, EncryptionKey);
    #     byte[] clearBytes = Encoding.Unicode.GetBytes(strEncrypted);
    #     using (Aes encryptor = Aes.Create())
    #     {
    #         Rfc2898DeriveBytes pdb = new Rfc2898DeriveBytes(EncryptionKey, new byte[] { 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f });
    #         encryptor.Key = pdb.GetBytes(32);
    #         encryptor.IV = pdb.GetBytes(16);
    #         using (MemoryStream ms = new MemoryStream())
    #         {
    #             using (CryptoStream cs = new CryptoStream(ms, encryptor.CreateEncryptor(), CryptoStreamMode.Write))
    #             {
    #                 cs.Write(clearBytes, 0, clearBytes.Length);
    #                 cs.Close();
    #             }
    #             strEncrypted = Convert.ToBase64String(ms.ToArray());
    #         }
    #     }
    #     return strEncrypted;

    # }
