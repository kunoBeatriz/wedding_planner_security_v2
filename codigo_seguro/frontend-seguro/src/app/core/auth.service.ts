import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { environment } from './environments';
import { Creds, TokenResponse } from './models';
import { tap } from 'rxjs/operators';

const TOKEN_KEY = 'jwt_token';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);

  login(data: Creds){
    console.log("data",data);

    return this.http.post<TokenResponse>(`${environment.api}/api/login`, data).pipe(
      tap(res => localStorage.setItem(TOKEN_KEY, res.token))
    );
  }

  register(data: Creds){
    return this.http.post<{ok: boolean}>(`${environment.api}/api/register`, data);
  }

  logout(){
    localStorage.removeItem(TOKEN_KEY);
  }

  isLoggedIn(){
    return !!localStorage.getItem(TOKEN_KEY);
  }

  getToken(){
    return localStorage.getItem(TOKEN_KEY);
  }
}
