import { create } from 'zustand';

let toastCounter = 0;

/**
 * Etat UI global (Zustand) : toasts, barre laterale mobile.
 * L'etat serveur est gere par React Query, pas ici.
 */
export const useUiStore = create((set) => ({
  toasts: [],
  // Ouverte par defaut sur grand ecran, fermee (tiroir) sur mobile.
  sidebarOpen: typeof window === 'undefined' || window.innerWidth > 960,
  addToast: (message, tone = 'info', duration = 4000) => {
    const id = ++toastCounter;
    set((state) => ({ toasts: [...state.toasts, { id, message, tone }] }));
    if (duration > 0) {
      setTimeout(() => {
        set((state) => ({ toasts: state.toasts.filter((t) => t.id !== id) }));
      }, duration);
    }
    return id;
  },
  removeToast: (id) => set((state) => ({ toasts: state.toasts.filter((t) => t.id !== id) })),
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  closeSidebar: () => set({ sidebarOpen: false }),
}));

export const useToast = () => useUiStore((state) => state.addToast);
