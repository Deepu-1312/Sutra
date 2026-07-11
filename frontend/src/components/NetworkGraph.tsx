import React, { useEffect, useRef, useState } from 'react';
import cytoscape from 'cytoscape';

interface NetworkGraphProps {
  elements: any[];
  onNodeClick?: (nodeData: any) => void;
  className?: string;
}

const NetworkGraph: React.FC<NetworkGraphProps> = ({ elements, onNodeClick, className }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // Define community colors (Louvain partition coloring)
    const communityColors = [
      '#fa5252', // red
      '#4c6ef5', // indigo
      '#12b886', // teal
      '#fab005', // yellow
      '#be4bdb', // grape
      '#fd7e14', // orange
      '#15aabf', // cyan
      '#82c91e', // lime
      '#e64980', // pink
      '#7950f2', // violet
    ];

    // Initialize Cytoscape
    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      boxSelectionEnabled: false,
      autounselectify: true,
      style: [
        {
          selector: 'node',
          style: {
            'content': 'data(label)',
            'text-valign': 'bottom',
            'text-margin-y': 6,
            'color': '#c1c2c5',
            'font-family': 'Inter, sans-serif',
            'font-size': '11px',
            'font-weight': 'bold',
            'background-color': (node: any) => {
              const type = node.data('type');
              if (type === 'accused') {
                return node.data('rowdy_sheeter') ? '#c92a2a' : '#fa5252';
              }
              if (type === 'incident') return '#fd7e14';
              if (type === 'account') return '#12b886';
              return '#868e96';
            },
            'width': (node: any) => node.data('size') || 30,
            'height': (node: any) => node.data('size') || 30,
            'border-width': (node: any) => {
              const type = node.data('type');
              if (type === 'accused' && node.data('rowdy_sheeter')) return 3;
              return 1.5;
            },
            'border-color': (node: any) => {
              const type = node.data('type');
              if (type === 'accused' && node.data('rowdy_sheeter')) return '#ffd43b'; // gold border for rowdy sheeter
              return '#1a1b2e';
            },
            'overlay-opacity': 0,
            'text-background-opacity': 0.7,
            'text-background-color': '#101119',
            'text-background-padding': '3px',
            'text-background-shape': 'roundrectangle'
          }
        },
        {
          selector: 'node[type="incident"]',
          style: {
            'shape': 'hexagon',
            'background-color': '#e8590c'
          }
        },
        {
          selector: 'node[type="account"]',
          style: {
            'shape': 'round-rectangle',
            'background-color': '#0ca678'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': (edge: any) => {
              const type = edge.data('type');
              if (type === 'transaction') {
                const amount = edge.data('amount') || 0;
                return Math.min(6, 1.5 + (amount / 50000));
              }
              return 1.5;
            },
            'line-color': (edge: any) => {
              const type = edge.data('type');
              if (type === 'transaction') return '#2b8a3e'; // green transaction lines
              if (type === 'co_offending') return '#495057';
              return '#868e96';
            },
            'target-arrow-color': (edge: any) => {
              const type = edge.data('type');
              if (type === 'transaction') return '#2b8a3e';
              return '#868e96';
            },
            'target-arrow-shape': (edge: any) => {
              return edge.data('type') === 'transaction' ? 'triangle' : 'none';
            },
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-family': 'Inter, sans-serif',
            'font-size': '8px',
            'font-weight': 'bold',
            'color': '#a6a7ab',
            'text-background-opacity': 0.8,
            'text-background-color': '#101119',
            'text-background-padding': '2px',
            'text-background-shape': 'roundrectangle',
            'text-rotation': 'autorotate'
          }
        },
        // Highlight active elements
        {
          selector: '.highlighted',
          style: {
            'background-color': '#fab005',
            'line-color': '#fab005',
            'target-arrow-color': '#fab005',
            'transition-property': 'background-color, line-color, target-arrow-color',
            'transition-duration': 0.3
          }
        },
        {
          selector: '.dimmed',
          style: {
            'opacity': 0.25
          }
        }
      ],
      layout: {
        name: 'cose',
        idealEdgeLength: (edge: any) => 80,
        nodeOverlap: 20,
        refresh: 20,
        fit: true,
        padding: 40,
        randomize: false,
        componentSpacing: 100,
        nodeRepulsion: (node: any) => 400000,
        edgeElasticity: (edge: any) => 100,
        nestingFactor: 5,
        gravity: 80,
        numIter: 1000,
        initialTemp: 200,
        coolingFactor: 0.95,
        minTemp: 1.0
      } as any
    });

    cyRef.current = cy;

    // Node click handler
    cy.on('tap', 'node', (evt) => {
      const node = evt.target;
      const data = node.data();
      if (onNodeClick) {
        onNodeClick(data);
      }

      // Highlight target node and its direct neighbors
      const neighborhood = node.neighborhood().add(node);
      cy.elements().removeClass('highlighted').addClass('dimmed');
      neighborhood.removeClass('dimmed').addClass('highlighted');
    });

    // Clear highlights on background click
    cy.on('tap', (evt) => {
      if (evt.target === cy) {
        cy.elements().removeClass('highlighted').removeClass('dimmed');
        if (onNodeClick) {
          onNodeClick(null);
        }
      }
    });

    return () => {
      cy.destroy();
    };
  }, [elements, onNodeClick]);

  // Redraw layout helper
  const handleRecalculateLayout = () => {
    if (cyRef.current) {
      cyRef.current.layout({ name: 'cose', fit: true, padding: 30 } as any).run();
    }
  };

  return (
    <div className={`relative ${className || ''}`}>
      <div ref={containerRef} className="w-full h-full min-h-[480px]" />
      <button
        onClick={handleRecalculateLayout}
        className="absolute bottom-4 right-4 px-3 py-1 bg-surface-900 hover:bg-surface-800 border border-gray-800 rounded text-[11px] font-bold text-gray-300 transition z-10"
      >
        🔄 Reset Layout
      </button>
    </div>
  );
};

export default NetworkGraph;
