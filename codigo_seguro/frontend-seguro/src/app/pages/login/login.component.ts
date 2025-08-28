import { Component, inject } from '@angular/core';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../core/auth.service';

@Component({
  standalone: true,
  selector: 'app-login',
  imports: [ReactiveFormsModule, CommonModule, RouterLink],
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.css']
})
export class LoginComponent {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);

  form = this.fb.group({
    username: ['', [Validators.required, Validators.minLength(3)]],
    password: ['', [Validators.required, Validators.minLength(6)]]
  });

  loading = false;
  error = '';

  submit(){
    this.error = '';
    if(this.form.invalid) return;
    this.loading = true;
    this.auth.login(this.form.value as any).subscribe({
      next: (res) => {
        console.log("res",res);

        this.loading = false;
        this.router.navigateByUrl('/')
      },
      error: (e) => {
        this.loading = false;
        this.error = e?.error?.detail || 'Error de autenticación';
      }
    })
  }

  makeDemo(){
    this.auth.register(this.form.value as any).subscribe({
      next: () => this.submit(),
      error: () => this.submit()
    });
  }
}
