export const metadata = {
  title: "NewsPsy",
  description: "Busca inteligente de notícias em Psicologia/Psicoterapia/Neurociência",
};

import "./../styles/globals.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-br">
      <body>{children}</body>
    </html>
  );
}
