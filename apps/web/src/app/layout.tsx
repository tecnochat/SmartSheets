import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "SmartSheets - Chat Inteligente",
  description: "Asistente inteligente conectado a Google Sheets para analizar y gestionar tus datos.",
  manifest: "/manifest.json",
  icons: { icon: "/logo.png", apple: "/logo.png" },
  appleWebApp: { capable: true, statusBarStyle: "black-translucent", title: "SmartSheets" },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
  themeColor: "#22C55E",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <head>
        <meta name="apple-mobile-web-app-capable" content="yes" />
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
        <link rel="apple-touch-icon" href="/logo.png" />
        <link rel="shortcut icon" href="/logo.png" type="image/png" />
      </head>
      <body className={inter.className} style={{ backgroundColor: "#14162B", color: "#FFFFFF" }}>
        {children}
        <script dangerouslySetInnerHTML={{ __html: `
          let deferredPrompt=null;
          window.addEventListener('beforeinstallprompt',(e)=>{
            e.preventDefault();deferredPrompt=e;
            const btn=document.createElement('div');
            btn.className='install-banner';
            btn.innerHTML='<span>📱 Instalar SmartSheets</span><button id=\\'install-btn\\'>Instalar</button>';
            btn.style.cssText='position:fixed;bottom:80px;left:12px;right:12px;background:linear-gradient(90deg,#22C55E 0%,#4ADE80 100%);color:white;padding:12px 16px;border-radius:12px;display:flex;align-items:center;justify-content:space-between;z-index:9999;font-size:14px;box-shadow:0 4px 12px rgba(0,0,0,0.3);font-family:system-ui;max-width:400px;margin:0 auto';
            document.body.appendChild(btn);
            document.getElementById('install-btn').onclick=async()=>{deferredPrompt.prompt();const r=await deferredPrompt.userChoice;deferredPrompt=null;btn.remove()};
          });
          if('serviceWorker'in navigator){window.addEventListener('load',()=>{navigator.serviceWorker.register('/sw.js')})}
        ` }} />
      </body>
    </html>
  );
}
