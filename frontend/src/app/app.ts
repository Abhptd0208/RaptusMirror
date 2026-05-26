import { Component, inject, signal } from '@angular/core';  // Added Component
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

interface Recommendation {
  id: string;
  title: string;
  author: string;
  genre: string;
  description: string;
  explanation: string;
  match_score: number;
}

interface PersonalityProfile {
  traits: string[];
  genres: string[];
  reading_style: string;
  preferred_time: string;
  summary: string;
}

interface RecommendResult {
  personality: PersonalityProfile;
  recommendations: Recommendation[];
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.html',  // Changed from './app.html'
  styleUrls: ['./app.css']    // Changed from styleUrl to styleUrls (plural) and corrected name
})
export class App {
  http = inject(HttpClient);

  description = signal('');
  loading = signal(false);
  error = signal('');
  result = signal<RecommendResult | null>(null);

  getRecommendations() {
    if (this.description().trim().length < 10) {
      this.error.set('Please write at least a sentence about yourself.');
      return;
    }

    this.loading.set(true);
    this.error.set('');
    this.result.set(null);

    this.http.post<RecommendResult>(
      'http://localhost:8000/recommend',
      { description: this.description() }
    ).subscribe({
      next: (data) => {
        this.result.set(data);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Could not connect to backend. Is it running on port 8000?');
        this.loading.set(false);
      }
    });
  }
}