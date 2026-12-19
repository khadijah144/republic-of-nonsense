import './globals.css';
import type { Metadata } from 'next';
export const metadata: Metadata = { title: 'Republic of Nonsense', description: 'A fictional civic portal for disputes of the utmost unimportance.', openGraph: { title: 'Republic of Nonsense', description: 'Official records of unofficial matters.' } };
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html>; }
