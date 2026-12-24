import { useEffect, useRef, useState } from 'react';
import { getToken } from '../services/api';
import { useUiStore } from '../store/uiStore';

function wsUrl(token) {
  if (import.meta.env.VITE_WS_URL) return `${import.meta.env.VITE_WS_URL}?token=${encodeURIComponent(token)}`;
  const proto = window.location.protocol === 'https:' ? 'wss' : 'ws';
  return `${proto}://${window.location.host}/ws?token=${encodeURIComponent(token)}`;
}

/**
 * Connexion WebSocket authentifiee avec reconnexion exponentielle.
 * Affiche un toast a chaque message reçu (ex. nouveau document collecte).
 */
export function useWebSocket() {
  const [connected, setConnected] = useState(false);
  const addToast = useUiStore((s) => s.addToast);
  const retryRef = useRef(0);
  const timerRef = useRef(null);

  useEffect(() => {
    let closed = false;
    let socket = null;

    const connect = () => {
      const token = getToken();
      if (!token || closed) return;
      socket = new WebSocket(wsUrl(token));
      socket.onopen = () => {
        retryRef.current = 0;
        setConnected(true);
        socket.send('ping');
      };
      socket.onmessage = (event) => {
        if (event.data === 'pong') return;
        addToast(event.data, 'info');
      };
      socket.onclose = () => {
        setConnected(false);
        if (closed) return;
        retryRef.current += 1;
        const delay = Math.min(30000, 1000 * 2 ** retryRef.current);
        timerRef.current = setTimeout(connect, delay);
      };
      socket.onerror = () => socket.close();
    };

    connect();
    return () => {
      closed = true;
      if (timerRef.current) clearTimeout(timerRef.current);
      if (socket) socket.close();
    };
  }, [addToast]);

  return { connected };
}
