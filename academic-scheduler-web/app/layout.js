import './globals.css';

export const metadata = {
  title: 'جدول الدوام الأكاديمي | Academic Attendance Scheduler',
  description: 'تصفية أيام العمل وتصدير كشف الحضور الرسمي — Filter working days and export the official attendance sheet',
  manifest: '/manifest.json',
  appleWebApp: {
    capable: true,
    statusBarStyle: 'black-translucent',
    title: 'جدول الدوام',
  },
};

export const viewport = {
  themeColor: '#0F2557',
  width: 'device-width',
  initialScale: 1,
  maximumScale: 1,
};

export default function RootLayout({ children }) {
  return (
    <html lang="ar" dir="rtl">
      <head>
        <link rel="icon" href="/favicon.ico" />
        <link rel="apple-touch-icon" href="/icon-192.png" />
        <link rel="manifest" href="/manifest.json" />
        <meta name="theme-color" content="#0F2557" />
        <meta name="apple-mobile-web-app-capable" content="yes" />
        <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
      </head>
      <body>{children}</body>
    </html>
  );
}
