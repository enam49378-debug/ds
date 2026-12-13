using System;
using System.Diagnostics;
using System.Linq;
using System.Text;
class ClangHome {
 static string Q(string arg) {
  StringBuilder s=new StringBuilder("\"");int n=0;
  foreach(char c in arg){if(c=='\\'){n++;continue;} if(c=='"'){s.Append('\\',n*2+1);s.Append(c);n=0;continue;}s.Append('\\',n);n=0;s.Append(c);}
  s.Append('\\',n*2);s.Append('"');return s.ToString();
 }
 static int Main(string[] args){
  var info=new ProcessStartInfo(@"F:\Seagate\3ds\Logica\Laboratorio-capacidad\tools\llvm-mingw-20240619-ucrt-x86_64\bin\clang.exe",string.Join(" ",args.Select(a=>Q(a=="-O2"?"-O1":a))));
  info.UseShellExecute=false;info.CreateNoWindow=true;
  using(var p=Process.Start(info)){p.WaitForExit();return p.ExitCode;}
 }
}
