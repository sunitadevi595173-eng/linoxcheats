// ============================================================
//   HydraAuth.cs  —  HydraAuth SDK
//   Place this file anywhere in your project.
//   DO NOT modify this file. Configure inside Form1.cs
// ============================================================

using System;
using System.IO;
using System.Management;
using System.Net;
using System.Text;
using Newtonsoft.Json;

// ──────────────────────────────────────────────────────────────
//  api  —  Main SDK class
//  Usage (inside Form1.cs):
//
//      public static api HydraAuthApp = new api(
//          name:    "Your App Name",
//          ownerid: "ems_xxxxxxxxxxxxxxxx",   <- your API key
//          version: "1"
//          // path: @"C:\Updates\"            <- optional
//      );
// ──────────────────────────────────────────────────────────────
public class api
{
    // Internal config
    private readonly string _name;
    private readonly string _ownerid;   // This is your API key
    private readonly string _version;
    private readonly string _path;
    private const string Server = "https://sagarauth.onrender.com/login";

    // Public response object (read after login)
    public Response response = new Response();

    // Constructor
    public api(string name, string ownerid, string version, string path = null)
    {
        _name = name;
        _ownerid = ownerid;
        _version = version;
        _path = path;
    }

    // login() - Authenticate user against HydraAuth server
    public void login(string username, string password)
    {
        try
        {
            string hwid = GetHWID();

            var payload = new
            {
                api_key = _ownerid,
                username = username,
                password = password,
                hwid = hwid
            };

            string json = JsonConvert.SerializeObject(payload);
            byte[] bytes = Encoding.UTF8.GetBytes(json);

            var req = (HttpWebRequest)WebRequest.Create(Server + "/api/auth/validate");
            req.Method = "POST";
            req.ContentType = "application/json";
            req.ContentLength = bytes.Length;
            req.Timeout = 10000;

            using (var stream = req.GetRequestStream())
                stream.Write(bytes, 0, bytes.Length);

            var res = (HttpWebResponse)req.GetResponse();

            using (var reader = new StreamReader(res.GetResponseStream()))
            {
                string raw = reader.ReadToEnd();
                dynamic parsed = JsonConvert.DeserializeObject(raw);

                if (parsed.success == true)
                {
                    response.status = "success";
                    response.message = (string)parsed.message;
                }
                else
                {
                    response.status = "error";
                    response.message = (string)parsed.message;
                }
            }
        }
        catch (WebException ex) when (ex.Response != null)
        {
            using (var reader = new StreamReader(ex.Response.GetResponseStream()))
            {
                string raw = reader.ReadToEnd();
                try
                {
                    dynamic parsed = JsonConvert.DeserializeObject(raw);
                    response.status = "error";
                    response.message = (string)parsed.message;
                }
                catch
                {
                    response.status = "error";
                    response.message = "Server error. Please try again.";
                }
            }
        }
        catch (Exception ex)
        {
            response.status = "error";
            response.message = "Connection failed: " + ex.Message;
        }
    }

    // GetLatestMessage() - Fetch admin broadcast message
    public string GetLatestMessage(string username)
    {
        try
        {
            var payload = new
            {
                api_key = _ownerid,
                username = username
            };

            string json = JsonConvert.SerializeObject(payload);
            byte[] bytes = Encoding.UTF8.GetBytes(json);

            var req = (HttpWebRequest)WebRequest.Create(Server + "/api/message/latest");
            req.Method = "POST";
            req.ContentType = "application/json";
            req.ContentLength = bytes.Length;
            req.Timeout = 5000;

            using (var stream = req.GetRequestStream())
                stream.Write(bytes, 0, bytes.Length);

            var res = (HttpWebResponse)req.GetResponse();

            using (var reader = new StreamReader(res.GetResponseStream()))
            {
                string raw = reader.ReadToEnd();
                dynamic parsed = JsonConvert.DeserializeObject(raw);
                return (string)parsed.message ?? "";
            }
        }
        catch
        {
            return "";
        }
    }

    // GetHWID() - Hardware fingerprint (CPU ID)
    public static string GetHWID()
    {
        try
        {
            var searcher = new ManagementObjectSearcher("SELECT ProcessorId FROM Win32_Processor");
            foreach (ManagementObject obj in searcher.Get())
                return obj["ProcessorId"]?.ToString() ?? "UNKNOWN_HWID";
        }
        catch { }
        return "UNKNOWN_HWID";
    }

    // Response - Holds result of last login() call
    public class Response
    {
        public string status = "";   // "success" or "error"
        public string message = "";   // Human-readable result
    }
}


// ============================================================
//  HOW TO USE  -  Paste this inside your Form1.cs
// ============================================================
//
//  STEP 1 - Declare HydraAuthApp at the top of Form1 class:
//
//      public partial class Form1 : Form
//      {
//          public static api HydraAuthApp = new api(
//              name:    "MyApp",
//              ownerid: "ems_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
//              version: "1"
//              // path: @"C:\Updates\"   <- optional
//          );
//      }
//
//  STEP 2 - Call login on your button click:
//
//      HydraAuthApp.login(guna2TextBox1.Text, guna2TextBox2.Text);
//
//      if (HydraAuthApp.response.status == "success")
//      {
//          string msg = HydraAuthApp.GetLatestMessage(guna2TextBox1.Text);
//          if (!string.IsNullOrEmpty(msg))
//          {
//              var dlg     = new Guna2MessageDialog();
//              dlg.Caption = "Admin Message";
//              dlg.Text    = msg;
//              dlg.Icon    = MessageDialogIcon.Warning;
//              dlg.Buttons = MessageDialogButtons.OK;
//              dlg.Show();
//          }
//          Form2 main = new Form2();
//          main.Show();
//          this.Hide();
//      }
//      else
//      {
//          statusLabel.Text = "Status: " + HydraAuthApp.response.message;
//      }
//
// ============================================================
