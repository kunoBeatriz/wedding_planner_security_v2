import { Component, inject, signal, computed } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { GuestsService } from './guests.service';
import { GuestIn, GuestOut } from '../../core/models';

@Component({
  standalone: true,
  selector: 'app-guests',
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './guests.component.html',
  styleUrls: ['./guests.component.css']
})
export class GuestsComponent {
  private fb = inject(FormBuilder);
  private api = inject(GuestsService);

  guests = signal<GuestOut[]>([]);
  loading = signal(false);
  selectedId = signal<number | null>(null);

  form = this.fb.group({
    name: ['', Validators.required],
    table_number: [0, [Validators.required, Validators.min(0)]],
    side: ['novio', Validators.required],
    obsequio: [''],
    cerveza: [''],
    dinero: [0],
    presente: ['']
  });

  filtered = computed(() => this.guests());

  ngOnInit(){
    this.load();
  }

  load(){
    this.loading.set(true);
    this.api.list().subscribe({
      next: (rows) => { this.guests.set(rows); this.loading.set(false); },
      error: () => this.loading.set(false)
    })
  }

  edit(row: GuestOut){
    this.selectedId.set(row.id);
    this.form.patchValue({
      name: row.name,
      table_number: row.table_number,
      side: row.side,
      obsequio: row.obsequio || '',
      cerveza: row.cerveza || '',
      dinero: row.dinero || 0,
      presente: row.presente || ''
    });
  }

  reset(){
    this.selectedId.set(null);
    this.form.reset({ name: '', table_number: 0, side: 'novio', obsequio: '', cerveza: '', dinero: 0, presente: '' });
  }

  submit(){
    const payload = this.form.value as GuestIn;
    if(this.selectedId()){ // update
      this.api.update(this.selectedId()!, payload).subscribe({
        next: () => { this.reset(); this.load(); },
        error: () => {}
      });
    } else { // create
      this.api.create(payload).subscribe({
        next: () => { this.reset(); this.load(); },
        error: () => {}
      });
    }
  }

  remove(id: number){
    if(!confirm('¿Eliminar invitado?')) return;
    this.api.delete(id).subscribe({ next: () => this.load() });
  }
}
