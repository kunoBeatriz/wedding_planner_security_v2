import { Component, inject } from '@angular/core';
import { RouterOutlet, Router } from '@angular/router';
import { NgIf } from '@angular/common';
import { AuthService } from './core/auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, NgIf],
  template: `
    <nav class="nav">
      <a routerLink="/" class="brand">Boda App</a>
      <div class="spacer"></div>
      <button *ngIf="auth.isLoggedIn()" (click)="logout()">Salir</button>
    </nav>
    <router-outlet></router-outlet>
  `,
  styles: [`
    .nav{display:flex;gap:1rem;align-items:center;padding:.75rem 1rem;border-bottom:1px solid #eee}
    .brand{font-weight:600;text-decoration:none}
    .spacer{flex:1}
    button{padding:.5rem .8rem;border:1px solid #ddd;border-radius:.5rem;background:#fafafa;cursor:pointer}
  `]
})
export class AppComponent {
  private router = inject(Router);
  auth = inject(AuthService);
  logout(){
    this.auth.logout();
    this.router.navigateByUrl('/login');
  }
}
