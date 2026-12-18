#Requires -Version 7.0
# Scan by default. An explicit output must be a new PNG file.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Atlas,
    [ValidateRange(1,64)][int]$Radius = 12,
    [string]$OutputPng
)
$ErrorActionPreference = 'Stop'
if (-not $IsWindows) { throw 'Requires Windows and PowerShell 7.' }
$inputFile = (Get-Item -LiteralPath $Atlas -Force).FullName
$dest = $null
if ($OutputPng) {
    $dest = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPng)
    if ([IO.Path]::GetExtension($dest) -ne '.png' -or (Test-Path -LiteralPath $dest)) {
        throw 'Choose a new .png path. Existing files are protected.'
    }
}
if (-not ('Live2DAtlasBleed' -as [type])) {
    Add-Type -AssemblyName System.Drawing
    $refs = @('System.Drawing.Common','System.Drawing.Primitives','System.ComponentModel.Primitives')
    foreach ($lib in 'System.Private.Windows.Core','System.Private.Windows.GdiPlus') {
        if (Test-Path -LiteralPath "$PSHOME/$lib.dll") { $refs += $lib }
    }
    Add-Type -ReferencedAssemblies $refs -TypeDefinition @'
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class Live2DAtlasBleed {
    static byte[] Pixels(Bitmap b) {
        var a = new byte[checked(b.Width*b.Height*4)];
        var d = b.LockBits(new Rectangle(0,0,b.Width,b.Height),
                           ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
        try {
            if (d.Stride != b.Width*4) throw new InvalidDataException("Unexpected row stride");
            Marshal.Copy(d.Scan0,a,0,a.Length);
        } finally { b.UnlockBits(d); }
        return a;
    }

    // Visit transparent pixels in increasing Manhattan distance from the visible edge.
    // Seed in raster order for deterministic ties. Never propagate across row boundaries.
    static int Spread(byte[] a,int w,int h,int radius) {
        int n=w*h, head=0, tail=0, changes=0;
        var seen=new bool[n];
        var q=new int[n];
        for(int j=0;j<n;j++) seen[j]=a[4*j+3]!=0;
        for(int j=0;j<n;j++) {
            if(!seen[j]) continue;
            if((j%w>0 && !seen[j-1]) || (j%w<w-1 && !seen[j+1]) ||
               (j>=w && !seen[j-w]) || (j<n-w && !seen[j+w])) q[tail++]=j;
        }
        for(int layer=0;layer<radius && head<tail;layer++) {
            int stop=tail;
            while(head<stop) {
                int j=q[head++];
                void Visit(int k) {
                    if(seen[k]) return;
                    bool changed=false;
                    for(int c=0;c<3;c++) {
                        if(a[4*k+c]!=a[4*j+c]) changed=true;
                        a[4*k+c]=a[4*j+c];
                    }
                    if(changed) changes++;
                    seen[k]=true;
                    q[tail++]=k;
                }
                if(j%w>0) Visit(j-1);
                if(j%w<w-1) Visit(j+1);
                if(j>=w) Visit(j-w);
                if(j<n-w) Visit(j+w);
            }
        }
        return changes;
    }

    public static int[] Run(string path,int radius,string dest) {
        int w,h;
        byte[] original;
        using(var stream=File.OpenRead(path)) {
            var hdr=new byte[26];
            if(stream.Read(hdr,0,26)!=26 || BitConverter.ToString(hdr,0,8)!="89-50-4E-47-0D-0A-1A-0A"
               || hdr[24]!=8 || hdr[25]!=6)
                throw new InvalidDataException("Expected an 8-bit RGBA PNG atlas");
            stream.Position=0;
            using(var b=new Bitmap(stream)) {
                w=b.Width; h=b.Height;
                original=Pixels(b);
            }
        }
        var a=(byte[])original.Clone();
        int count=Spread(a,w,h,radius);
        if(!String.IsNullOrEmpty(dest)) {
            using(var png=new MemoryStream()) {
                using(var b=new Bitmap(w,h,PixelFormat.Format32bppArgb)) {
                    var d=b.LockBits(new Rectangle(0,0,w,h),ImageLockMode.WriteOnly,PixelFormat.Format32bppArgb);
                    try { Marshal.Copy(a,0,d.Scan0,a.Length); } finally { b.UnlockBits(d); }
                    b.Save(png,ImageFormat.Png);
                }
                png.Position=0;
                using(var check=new Bitmap(png)) {
                    if(check.Width!=w || check.Height!=h) throw new InvalidDataException("Size mismatch");
                    var saved=Pixels(check);
                    for(int j=0;j<a.Length;j++) {
                        if(saved[j]!=a[j] || ((j%4==3 || original[j|3]!=0) && saved[j]!=original[j]))
                            throw new InvalidDataException("PNG verification failed");
                    }
                }
                using(var file=new FileStream(dest,FileMode.CreateNew,FileAccess.Write)) png.WriteTo(file);
            }
        }
        return new int[]{w,h,count};
    }
}
'@
}
$result = [Live2DAtlasBleed]::Run($inputFile,$Radius,$dest)
[pscustomobject]@{
    width=$result[0]; height=$result[1]; radius=$Radius
    differingTransparentPixels=$result[2]; output=$dest
    mode=$(if ($dest) { 'verified-export' } else { 'scan' })
} | ConvertTo-Json
