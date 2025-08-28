import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from './auth.service';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-logout',
  standalone: true,
  template: `<button (click)="logout()">Cerrar sesión</button>`
})
export class LogoutComponent {
  constructor(private auth: AuthService, private router: Router, private http: HttpClient) {}

  logout() {
    this.http.post('/api/logout', {}).subscribe({
      next: _ => {
        this.auth.logout();
        this.router.navigateByUrl('/');
      },
      error: _ => {
        this.auth.logout(); // Aun así cerrar sesión local
        this.router.navigateByUrl('/');
      }
    });
  }
}
