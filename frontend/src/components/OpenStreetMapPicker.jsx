import React, { useEffect, useState } from 'react';
import { Circle, CircleMarker, MapContainer, TileLayer, useMap, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

const DEFAULT_CENTER = [20.5937, 78.9629];
function Recenter({ point, shopLocation }) {
  const map = useMap();
  useEffect(() => {
    const center = point || shopLocation;
    if (center) map.setView([center.latitude, center.longitude], point ? 15 : 12);
  }, [map, point, shopLocation?.latitude, shopLocation?.longitude]);
  return null;
}
function ClickToPick({ onPick }) {
  useMapEvents({ click(event) { onPick({ latitude: event.latlng.lat, longitude: event.latlng.lng }); } });
  return null;
}
export default function OpenStreetMapPicker({ value, onChange, shopLocation }) {
  const [notice, setNotice] = useState('');
  const locate = () => {
    if (!navigator.geolocation) { setNotice('Location is unavailable in this browser. Tap the map to place your pin.'); return; }
    setNotice('');
    navigator.geolocation.getCurrentPosition(({ coords }) => onChange({ latitude: coords.latitude, longitude: coords.longitude }), () => setNotice('Could not read your location. You can still tap the map to place the pin.'), { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 });
  };
  const tileUrl = import.meta.env.VITE_MAP_TILES_URL || 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
  return <div>
    <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
      <p className="text-xs text-[#778077]">Tap the map to place your delivery pin. The delivery limit is 10 km from the shop.</p>
      <div className="flex gap-2"><button type="button" className="rounded-lg border border-[#deded5] px-3 py-2 text-xs font-bold text-forest" onClick={locate}>Use my location</button>{value && <button type="button" className="rounded-lg border border-[#deded5] px-3 py-2 text-xs" onClick={() => onChange(null)}>Clear pin</button>}</div>
    </div>
    <MapContainer center={value ? [value.latitude, value.longitude] : shopLocation ? [shopLocation.latitude, shopLocation.longitude] : DEFAULT_CENTER} zoom={value ? 15 : shopLocation ? 12 : 5} scrollWheelZoom className="h-[300px] w-full rounded-xl border border-[#deded5]">
      <TileLayer url={tileUrl} attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>' />
      <ClickToPick onPick={onChange} /><Recenter point={value} shopLocation={shopLocation} />
      {shopLocation && <Circle center={[shopLocation.latitude, shopLocation.longitude]} radius={10000} pathOptions={{ color: '#376b4b', fillColor: '#719575', fillOpacity: 0.08 }} />}
      {value && <CircleMarker center={[value.latitude, value.longitude]} radius={9} pathOptions={{ color: '#fffefa', weight: 3, fillColor: '#a83b2a', fillOpacity: 1 }} />}
    </MapContainer>
    {value && <p className="mt-2 text-xs text-forest">Pin selected: {value.latitude.toFixed(6)}, {value.longitude.toFixed(6)}</p>}
    {notice && <p className="mt-2 text-xs text-red">{notice}</p>}
  </div>;
}
