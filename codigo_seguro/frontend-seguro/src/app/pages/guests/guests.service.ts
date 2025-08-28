import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../core/environments';
import { GuestIn, GuestOut } from '../../core/models';

@Injectable({ providedIn: 'root' })
export class GuestsService {
  private http = inject(HttpClient);
  private base = `${environment.api}/api/guests`;

  list(){ return this.http.get<GuestOut[]>(this.base); }
  create(data: GuestIn){ return this.http.post<GuestOut>(this.base, data); }
  update(id: number, data: GuestIn){ return this.http.put<GuestOut>(`${this.base}/${id}`, data); }
  delete(id: number){ return this.http.delete<{ok:boolean}>(`${this.base}/${id}`); }
}
