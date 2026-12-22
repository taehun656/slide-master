using System;
using System.IO;
using System.Text;
using System.Windows.Forms;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Web.WebView2.Core;
using System.Threading.Tasks;
class Host:Form {
 WebView2 w=new WebView2();
 [System.Runtime.InteropServices.DllImport("user32.dll")] static extern bool SetProcessDPIAware();
 [STAThread] static void Main(string[] a) {
  SetProcessDPIAware(); Application.EnableVisualStyles();
  Console.SetIn(new StreamReader(Console.OpenStandardInput(),Encoding.UTF8));Console.SetOut(new StreamWriter(Console.OpenStandardOutput(),new UTF8Encoding(false)){AutoFlush=true});
  Application.Run(new Host(a[0]));
 }
 Host(string folder){
  Text="Slide Master Studio 2.0.0"; Width=1270; Height=940; MinimumSize=new System.Drawing.Size(530,560);
  StartPosition=FormStartPosition.CenterScreen; Controls.Add(w);w.Dock=DockStyle.Fill;
  Shown+=async (s,e)=>{
   try{
    var env=await CoreWebView2Environment.CreateAsync(null,folder,new CoreWebView2EnvironmentOptions("--disable-background-networking --disable-features=msEdgeSidebarV2"));
    await w.EnsureCoreWebView2Async(env);
    var c=w.CoreWebView2; c.Settings.AreDevToolsEnabled=false;c.Settings.AreDefaultContextMenusEnabled=false;c.Settings.IsPasswordAutosaveEnabled=false;c.Settings.IsGeneralAutofillEnabled=false;
    c.NewWindowRequested+=(o,x)=>x.Handled=true;
    c.PermissionRequested+=(o,x)=>x.State=CoreWebView2PermissionState.Deny;
    c.NavigationStarting+=(o,x)=>{if(x.Uri!="about:blank" && !x.Uri.StartsWith("data:text/html")) x.Cancel=true;};
    c.WebMessageReceived+=(o,x)=>Console.WriteLine(x.WebMessageAsJson);
    w.NavigateToString(File.ReadAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"app.html")));
    await Task.Run(()=>{string line;while((line=Console.ReadLine())!=null){string msg=line;BeginInvoke((Action)(()=>c.PostWebMessageAsJson(msg)));}BeginInvoke((Action)Close);});
   }catch(Exception ex){MessageBox.Show("Microsoft Edge WebView2 Runtime 설치를 확인하세요. "+ex.Message);Close();}
  };
 }
}
