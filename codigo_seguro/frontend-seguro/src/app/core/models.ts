export interface TokenResponse { token: string; }

export interface Creds {
  username: string;
  password: string;
}

export interface GuestIn {
  name: string;
  table_number: number;
  side: string;
  obsequio?: string | null;
  cerveza?: string | null;
  dinero?: number | null;
  presente?: string | null;
}

export interface GuestOut {
  id: number;
  name: string;
  table_number: number;
  side: string;
  obsequio?: string | null;
  gift_id?: number | null;
  cerveza?: string | null;
  dinero?: number | null;
  presente?: string | null;
}
