import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import Button from '../components/common/Button';
import { buildQuery } from '../services/api';
import { formatDate, formatDateShort } from '../utils/formatDate';
import { formatNumber } from '../utils/formatNumber';
import { debounce } from '../utils/debounce';
import { decodeHtml } from '../utils/decodeHtml';

describe('utilitaires', () => {
  it('buildQuery ignore les valeurs vides', () => {
    expect(buildQuery({ q: 'linux', page: 0, vide: '', absent: null, flag: false })).toBe('?q=linux&page=0&flag=false');
    expect(buildQuery({})).toBe('');
  });

  it('formatNumber formate en francais', () => {
    expect(formatNumber(1234567)).toMatch(/1\s?234\s?567/);
    expect(formatNumber(undefined)).toBe('0');
  });

  it('formatDate gere les valeurs invalides', () => {
    expect(formatDate(null)).toBe('Non renseignée');
    expect(formatDate('pas-une-date')).toBe('Non renseignée');
    expect(formatDateShort('2026-01-15T10:00:00Z')).toBe('15/01/2026');
  });

  it('debounce retarde et peut etre annule', () => {
    vi.useFakeTimers();
    const fn = vi.fn();
    const debounced = debounce(fn, 200);
    debounced('a');
    debounced('b');
    expect(fn).not.toHaveBeenCalled();
    vi.advanceTimersByTime(199);
    expect(fn).not.toHaveBeenCalled();
    vi.advanceTimersByTime(1);
    expect(fn).toHaveBeenCalledOnce();
    expect(fn).toHaveBeenCalledWith('b');
    debounced('c');
    debounced.cancel();
    vi.advanceTimersByTime(300);
    expect(fn).toHaveBeenCalledOnce();
    vi.useRealTimers();
  });
});

describe('decodeHtml', () => {
  it("restitue l'apostrophe et les autres entites sans injecter de HTML", () => {
    expect(decodeHtml('Prestation d&#x27;un SOC externalisé')).toBe("Prestation d'un SOC externalisé");
    expect(decodeHtml('Audit &amp; conformité &quot;2026&quot;')).toBe('Audit & conformité "2026"');
    expect(decodeHtml('<script>alert(1)</script>')).toBe('<script>alert(1)</script>');
    expect(decodeHtml(null)).toBeNull();
    expect(decodeHtml('Texte simple')).toBe('Texte simple');
    expect(decodeHtml('OuScrap — veille')).toBe('OuScrap - veille');
  });
});

describe('Button', () => {
  it('rend le libelle et desactive pendant le chargement', () => {
    render(<Button loading>Enregistrer</Button>);
    const button = screen.getByRole('button', { name: 'Enregistrer' });
    expect(button).toBeDisabled();
    expect(button).toHaveClass('btn', 'btn--primary', 'btn--md');
  });
});
