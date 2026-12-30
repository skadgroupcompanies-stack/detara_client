import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata={title:'DETARA | Fine Diamond Jewellery · Client Demo',description:'Interactive DETARA V2 client demonstration — sample data and simulated checkout.'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>;}
