import { useUiStore } from '../../store/uiStore';
import Icon from './Icon';

/** Affiche la pile de notifications globales. */
export default function Toast() {
  const toasts = useUiStore((s) => s.toasts);
  const removeToast = useUiStore((s) => s.removeToast);
  if (!toasts.length) return null;
  return (
    <div className="toasts" role="status" aria-live="polite">
      {toasts.map((toast) => (
        <div key={toast.id} className={`toast toast--${toast.tone}`}>
          <span className="toast__message">{toast.message}</span>
          <button type="button" className="toast__close" onClick={() => removeToast(toast.id)} aria-label="Fermer">
            <Icon name="close" />
          </button>
        </div>
      ))}
    </div>
  );
}
