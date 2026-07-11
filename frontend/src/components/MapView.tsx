import React, { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import { getSpatialHotspots, getForecast, getRtmSurface } from '../services/api';

interface MapViewProps {
  district?: string;
  crimeHead?: string;
  className?: string;
  mapCenter?: [number, number] | null;
  mode?: 'spatial' | 'forecast' | 'rtm';
  onHexClick?: (h3Index: string, drivers: string[]) => void;
}

const MapView: React.FC<MapViewProps> = ({
  district,
  crimeHead,
  className,
  mapCenter,
  mode = 'spatial',
  onHexClick
}) => {
  const mapRef = useRef<HTMLDivElement>(null);
  const map = useRef<maplibregl.Map | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (!mapRef.current) return;

    map.current = new maplibregl.Map({
      container: mapRef.current,
      style: {
        version: 8,
        sources: {
          'carto-dark': {
            type: 'raster',
            tiles: ['https://basemaps.cartocdn.com/dark_all/{z}/{x}/{y}@2x.png'],
            tileSize: 256,
            attribution: '&copy; CARTO',
          },
        },
        layers: [
          { id: 'carto-dark-layer', type: 'raster', source: 'carto-dark' },
        ],
      },
      center: [77.5946, 12.9716], // Bengaluru
      zoom: 11, // Centered on city view for hotspots
      maxZoom: 18,
    });

    map.current.addControl(new maplibregl.NavigationControl(), 'top-right');

    map.current.on('load', () => setLoaded(true));

    return () => { map.current?.remove(); };
  }, []);

  // Update map viewport when district changes
  useEffect(() => {
    if (!loaded || !map.current || !district) return;
    
    // Zoom to district centroids
    const DISTRICT_CENTROIDS: Record<string, [number, number]> = {
      "Bengaluru City": [77.5946, 12.9716],
      "Mysuru": [76.6394, 12.2958],
      "Mangaluru": [74.8560, 12.9141],
      "Hubballi-Dharwad": [75.1240, 15.3647],
      "Kalaburagi": [76.8343, 17.3297],
      "Belagavi": [74.4977, 15.8497],
      "Davangere": [75.9218, 14.4644]
    };

    const centroid = DISTRICT_CENTROIDS[district];
    if (centroid) {
      map.current.flyTo({
        center: centroid,
        zoom: district === "Bengaluru City" ? 11 : 12,
        essential: true
      });
    }
  }, [loaded, district]);

  // Update map viewport when mapCenter changes (e.g. from alerts list)
  useEffect(() => {
    if (!loaded || !map.current || !mapCenter) return;
    map.current.flyTo({
      center: mapCenter,
      zoom: 14,
      essential: true
    });
  }, [loaded, mapCenter]);

  // Load H3 data depending on mode and render
  useEffect(() => {
    if (!loaded || !map.current) return;

    let dataPromise;
    if (mode === 'forecast') {
      dataPromise = getForecast(crimeHead || 'burglary');
    } else if (mode === 'rtm') {
      dataPromise = getRtmSurface(district || 'Bengaluru City', crimeHead || 'burglary');
    } else {
      const params: Record<string, string | number> = { resolution: 8 };
      if (district) params.district = district;
      if (crimeHead) params.crime_head = crimeHead;
      dataPromise = getSpatialHotspots(params);
    }

    dataPromise.then((res) => {
      let cells = [];
      if (mode === 'rtm') {
        cells = res.data?.result?.risk_surface || [];
      } else {
        cells = res.data?.result || [];
      }

      // Convert cells to GeoJSON FeatureCollection of Polygons
      const features = cells.map((cell: any) => ({
        type: 'Feature',
        geometry: {
          type: 'Polygon',
          coordinates: [cell.boundary]
        },
        properties: {
          h3_index: cell.h3_index,
          lat: cell.lat,
          lon: cell.lon,
          // spatial properties
          count: cell.count || 0,
          z_score: cell.z_score || 0,
          p_value: cell.p_value || 0,
          significance: cell.significance || 'NS',
          cluster_type: cell.cluster_type || 'NS',
          // forecast properties
          risk_score: cell.risk_score || 0,
          baseline_risk: cell.baseline_risk || 0,
          recent_excitation: cell.recent_excitation || 0,
          // rtm properties
          top_drivers: cell.top_drivers || [],
        }
      }));

      const geojson: any = {
        type: 'FeatureCollection',
        features: features
      };

      // Clean up previous layers/sources
      if (map.current!.getLayer('h3-hex-outline')) map.current!.removeLayer('h3-hex-outline');
      if (map.current!.getLayer('h3-hex-fill')) map.current!.removeLayer('h3-hex-fill');
      if (map.current!.getSource('h3-hotspots')) map.current!.removeSource('h3-hotspots');

      // Add H3 source
      map.current!.addSource('h3-hotspots', {
        type: 'geojson',
        data: geojson
      });

      // Fill layer styling based on Mode
      let fillColorExpression: any;
      let fillOpacityExpression: any;

      if (mode === 'forecast') {
        fillColorExpression = [
          'interpolate',
          ['linear'],
          ['get', 'risk_score'],
          0.0, '#495057',
          0.1, '#fcc419',
          0.4, '#f76707',
          1.0, '#f03e3e'
        ];
        fillOpacityExpression = [
          'interpolate',
          ['linear'],
          ['get', 'risk_score'],
          0.0, 0.1,
          0.1, 0.4,
          0.4, 0.7,
          1.0, 0.85
        ];
      } else if (mode === 'rtm') {
        fillColorExpression = [
          'interpolate',
          ['linear'],
          ['get', 'risk_score'],
          0.0, '#495057',
          0.2, '#0ca678',
          0.5, '#7048e8',
          0.8, '#d0bfff'
        ];
        fillOpacityExpression = [
          'interpolate',
          ['linear'],
          ['get', 'risk_score'],
          0.0, 0.1,
          0.2, 0.5,
          0.5, 0.75,
          0.8, 0.85
        ];
      } else {
        // Spatial hotspots
        fillColorExpression = [
          'match',
          ['get', 'significance'],
          'hot', '#fa5252',
          'cold', '#339af0',
          '#495057'
        ];
        fillOpacityExpression = [
          'match',
          ['get', 'significance'],
          'hot', 0.65,
          'cold', 0.45,
          0.12
        ];
      }

      map.current!.addLayer({
        id: 'h3-hex-fill',
        type: 'fill',
        source: 'h3-hotspots',
        paint: {
          'fill-color': fillColorExpression,
          'fill-opacity': fillOpacityExpression
        }
      });

      // Outline layer
      map.current!.addLayer({
        id: 'h3-hex-outline',
        type: 'line',
        source: 'h3-hotspots',
        paint: {
          'line-color': '#1a1b2e',
          'line-width': 1,
          'line-opacity': 0.8
        }
      });

      // Popup on click
      map.current!.on('click', 'h3-hex-fill', (e) => {
        const props = e.features?.[0]?.properties;
        if (!props) return;

        let htmlContent = '';
        if (mode === 'forecast') {
          htmlContent = `
            <div style="color:#1a1b2e;font-family:Inter;font-size:13px;max-width:240px;padding:2px">
              <strong>Cell ${props.h3_index}</strong><br/>
              <span style="color:#d9480f;font-weight:bold">🔥 Hawkes 7d Forecast</span><br/>
              <div style="margin-top:4px;border-top:1px solid #eee;padding-top:4px">
                Total Predicted Risk: <strong>${props.risk_score.toFixed(4)}</strong><br/>
                Baseline Risk: <strong>${props.baseline_risk.toFixed(4)}</strong>/wk<br/>
                Recent Self-Excitation: <strong>${props.recent_excitation.toFixed(4)}</strong>
              </div>
            </div>
          `;
        } else if (mode === 'rtm') {
          const drivers = typeof props.top_drivers === 'string' ? JSON.parse(props.top_drivers) : props.top_drivers;
          const driversList = drivers && drivers.length 
            ? drivers.map((d: string) => `<li>${d}</li>`).join('') 
            : 'No strong environmental drivers';
            
          htmlContent = `
            <div style="color:#1a1b2e;font-family:Inter;font-size:13px;max-width:240px;padding:2px">
              <strong>Cell ${props.h3_index}</strong><br/>
              <span style="color:#5c7cfa;font-weight:bold">🌳 Environmental RTM Risk</span><br/>
              <div style="margin-top:4px;border-top:1px solid #eee;padding-top:4px">
                Risk Probability: <strong>${(props.risk_score * 100).toFixed(1)}%</strong><br/>
                <div style="margin-top:6px;font-weight:bold;color:#495057">Top Environmental Drivers:</div>
                <ul style="margin:4px 0;padding-left:16px;color:#d9480f">${driversList}</ul>
              </div>
            </div>
          `;
          
          if (onHexClick) {
            onHexClick(props.h3_index, drivers || []);
          }
        } else {
          const typeLabel = props.significance === 'hot' ? '🔴 Hotspot (Gi*)' : props.significance === 'cold' ? '🔵 Coldspot (Gi*)' : '⚪ Not Significant';
          const clusterLabel = props.cluster_type !== 'NS' ? `LISA Cluster: ${props.cluster_type}` : 'LISA: Random distribution';
          
          htmlContent = `
            <div style="color:#1a1b2e;font-family:Inter;font-size:13px;max-width:240px;padding:2px">
              <strong>Cell ${props.h3_index}</strong><br/>
              <span style="color:${props.significance === 'hot' ? '#d9480f' : props.significance === 'cold' ? '#1c7ed6' : '#495057'};font-weight:bold">${typeLabel}</span><br/>
              <div style="margin-top:4px;border-top:1px solid #eee;padding-top:4px">
                Incident Count: <strong>${props.count}</strong><br/>
                Getis-Ord z-score: <strong>${props.z_score.toFixed(2)}</strong> (p=${props.p_value.toFixed(4)})<br/>
                <em>${clusterLabel}</em>
              </div>
            </div>
          `;
        }

        new maplibregl.Popup({ closeButton: true, className: 'sutra-popup' })
          .setLngLat(e.lngLat)
          .setHTML(htmlContent)
          .addTo(map.current!);
      });

      map.current!.on('mouseenter', 'h3-hex-fill', () => {
        map.current!.getCanvas().style.cursor = 'pointer';
      });
      map.current!.on('mouseleave', 'h3-hex-fill', () => {
        map.current!.getCanvas().style.cursor = '';
      });

    }).catch(console.error);
  }, [loaded, district, crimeHead, mode]);

  return (
    <div ref={mapRef} className={`w-full h-full rounded-xl ${className || ''}`} />
  );
};

export default MapView;
