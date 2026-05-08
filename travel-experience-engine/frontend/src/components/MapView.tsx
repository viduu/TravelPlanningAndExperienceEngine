import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

// Fix for default marker icons in Leaflet + React
// @ts-ignore
import markerIcon from 'leaflet/dist/images/marker-icon.png';
// @ts-ignore
import markerShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41]
});
L.Marker.prototype.options.icon = DefaultIcon;

interface MapViewProps {
  itinerary: any;
}

function ChangeView({ center }: { center: [number, number] }) {
  const map = useMap();
  map.setView(center, 13);
  return null;
}

const MapView: React.FC<MapViewProps> = ({ itinerary }) => {
  // Get all points from itinerary
  const points = itinerary.days.flatMap((d: any) => 
    d.activities.map((a: any) => ({
      lat: a.lat,
      lng: a.lng,
      name: a.location
    }))
  );

  const center: [number, number] = points.length > 0 
    ? [points[0].lat, points[0].lng] 
    : [48.8566, 2.3522]; // Default to Paris

  return (
    <div className="map-view glass">
      <MapContainer center={center} zoom={13} style={{ height: '100%', width: '100%', borderRadius: '15px' }}>
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        />
        <ChangeView center={center} />
        {points.map((p: any, i: number) => (
          <Marker key={i} position={[p.lat, p.lng]}>
            <Popup>{p.name}</Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
};

export default MapView;
