import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
import { MapPin } from 'lucide-react';

const OpenStreetMapPicker = lazy(() => import('./OpenStreetMapPicker'));
let googleMapsPromise;
function loadGoogleMaps(key) {
  if (window.google?.maps) return Promise.resolve(window.google.maps);
  if (googleMapsPromise) return googleMapsPromise;
  googleMapsPromise = new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(key)}&v=weekly`;
    script.async = true;
    script.defer = true;
    script.onload = () => window.google?.maps ? resolve(window.google.maps) : reject(new Error('Google Maps did not load.'));
    script.onerror = () => reject(new Error('Could not load Google Maps. Check the API key and internet connection.'));
    document.head.appendChild(script);
  });
  return googleMapsPromise;
}

function GoogleMapPicker({ apiKey, value, onChange, shopLocation }) {
  const elementRef = useRef(null);
  const mapRef = useRef(null);
  const markerRef = useRef(null);
  const [state, setState] = useState({ loading: true, error: '' });

  useEffect(() => {
    let active = true;
    loadGoogleMaps(apiKey).then(maps => {
      if (!active || !elementRef.current) return;
      const initial = value ? { lat: value.latitude, lng: value.longitude } : shopLocation ? { lat: shopLocation.latitude, lng: shopLocation.longitude } : { lat: 20.5937, lng: 78.9629 };
      const map = new maps.Map(elementRef.current, { center: initial, zoom: value ? 16 : shopLocation ? 12 : 5, mapTypeControl: false, streetViewControl: false, fullscreenControl: true });
      mapRef.current = map;
      if (shopLocation) new maps.Circle({ map, center: { lat: shopLocation.latitude, lng: shopLocation.longitude }, radius: 10000, strokeColor: '#376b4b', strokeOpacity: 0.8, strokeWeight: 2, fillColor: '#719575', fillOpacity: 0.08, clickable: false });
      if (value) markerRef.current = new maps.Marker({ map, position: initial, draggable: true, title: 'Delivery location' });
      map.addListener('click', event => {
        if (!event.latLng) return;
        const point = { latitude: event.latLng.lat(), longitude: event.latLng.lng() };
        if (!markerRef.current) {
          markerRef.current = new maps.Marker({ map, draggable: true, title: 'Delivery location' });
          markerRef.current.addListener('dragend', moved => onChange({ latitude: moved.latLng.lat(), longitude: moved.latLng.lng() }));
        }
        markerRef.current.setPosition(event.latLng);
        onChange(point);
      });
      if (markerRef.current) markerRef.current.addListener('dragend', event => onChange({ latitude: event.latLng.lat(), longitude: event.latLng.lng() }));
      setState({ loading: false, error: '' });
    }).catch(error => { if (active) setState({ loading: false, error: error.message || 'Google Maps could not load.' }); });
    return () => { active = false; };
  }, [apiKey, shopLocation?.latitude, shopLocation?.longitude]);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    if (!value) { markerRef.current?.setMap(null); markerRef.current = null; return; }
    const point = { lat: value.latitude, lng: value.longitude };
    if (!markerRef.current) {
      markerRef.current = new window.google.maps.Marker({ map, position: point, draggable: true, title: 'Delivery location' });
      markerRef.current.addListener('dragend', moved => onChange({ latitude: moved.latLng.lat(), longitude: moved.latLng.lng() }));
    }
    else markerRef.current.setPosition(point);
    map.setCenter(point);
    map.setZoom(16);
  }, [value]);

  const locate = () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(({ coords }) => onChange({ latitude: coords.latitude, longitude: coords.longitude }), () => setState(s => ({ ...s, error: 'Could not read your location. Tap the map to place the pin.' })), { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 });
  };
  if (state.error) return <div><div className="mb-2 rounded-lg bg-[#fff0ec] p-3 text-xs text-red">{state.error} Using the free map picker for now.</div><Suspense fallback={<div className="h-[300px] animate-pulse rounded-xl bg-[#ebe8de]"/>}><OpenStreetMapPicker value={value} onChange={onChange}/></Suspense></div>;
  return <div>
    <div className="mb-2 flex flex-wrap items-center justify-between gap-2"><p className="text-xs text-[#778077]">Tap the map or drag the pin to the delivery address.</p><div className="flex gap-2"><button type="button" className="rounded-lg border border-[#deded5] px-3 py-2 text-xs font-bold text-forest" onClick={locate}><MapPin size={13} className="mr-1 inline"/>Use my location</button>{value && <button type="button" className="rounded-lg border border-[#deded5] px-3 py-2 text-xs" onClick={() => onChange(null)}>Clear pin</button>}</div></div>
    <div ref={elementRef} className="h-[300px] w-full overflow-hidden rounded-xl border border-[#deded5]" />
    {state.loading && <div className="mt-2 text-xs text-[#778077]">Loading Google Maps…</div>}
    {value && <p className="mt-2 text-xs text-forest">Delivery pin selected: {value.latitude.toFixed(6)}, {value.longitude.toFixed(6)}</p>}
  </div>;
}

export default function DeliveryMap({ value, onChange, shopLocation }) {
  const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY?.trim();
  if (!apiKey) return <div><p className="mb-2 rounded-lg bg-[#f7f6f0] p-3 text-xs text-[#6c756d]">Google Maps key not configured yet. The free pin picker works until the key is added.</p><Suspense fallback={<div className="h-[300px] animate-pulse rounded-xl bg-[#ebe8de]"/>}><OpenStreetMapPicker value={value} onChange={onChange} shopLocation={shopLocation}/></Suspense></div>;
  return <GoogleMapPicker apiKey={apiKey} value={value} onChange={onChange} shopLocation={shopLocation}/>;
}
