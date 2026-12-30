import type {Product} from './seed';
export const API=(process.env.NEXT_PUBLIC_API_URL||'http://127.0.0.1:8000').replace(/\/$/,'');
export async function api<T>(path:string,options?:RequestInit):Promise<T>{
  const res=await fetch(`${API}/api/v1/${path.replace(/^\//,'')}`,{...options,headers:{'Content-Type':'application/json',...(options?.headers||{})},cache:'no-store'});
  if(!res.ok){let msg='Request failed';try{const d=await res.json();msg=d.error?.message||msg}catch{}throw new Error(msg)}
  return res.json() as Promise<T>;
}
export function gbp(v:number){return '£'+Math.round(v).toLocaleString('en-GB')}
export const CURRENCY_RATE:Record<string,number>={GBP:1,EUR:1.17,USD:1.31,NOK:13.7};
export function money(v:number,c:string){const symbol=({GBP:'£',EUR:'€',USD:'$',NOK:'kr ' } as Record<string,string>)[c]||'£';return symbol+Math.round(v*(CURRENCY_RATE[c]||1)).toLocaleString('en-GB')}
