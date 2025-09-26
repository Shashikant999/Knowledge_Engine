import React, { useEffect, useRef, useState } from 'react'
import { Box, Typography, CircularProgress } from '@mui/material'
import * as d3 from 'd3'

interface NetworkNode extends d3.SimulationNodeDatum {
  id: string
  label: string
  type: 'category' | 'publication' | 'keyword' | 'cluster'
  size: number
  keywords?: string[] // For cluster nodes
}

interface NetworkLink {
  source: string | NetworkNode
  target: string | NetworkNode
  weight: number
}

interface NetworkData {
  nodes: NetworkNode[]
  links: NetworkLink[]
}

const KnowledgeGraphVisualization: React.FC = () => {
  const svgRef = useRef<SVGSVGElement>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchNetworkData = async () => {
      try {
        const response = await fetch('http://localhost:5002/api/network')
        if (!response.ok) {
          throw new Error('Failed to fetch network data')
        }
        const data: NetworkData = await response.json()
        createVisualization(data)
        setLoading(false)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error')
        setLoading(false)
      }
    }

    fetchNetworkData()
  }, [])

  const createVisualization = (data: NetworkData) => {
    const svg = d3.select(svgRef.current)
    svg.selectAll("*").remove()

    const width = 800
    const height = 600

    svg.attr("width", width).attr("height", height)

    // Create container for zoom and pan
    const container = svg.append("g")

    // Color scale for different node types
    const colorScale = d3.scaleOrdinal<string>()
      .domain(['cluster', 'publication', 'keyword', 'category'])
      .range(['#1976d2', '#388e3c', '#f57c00', '#e91e63'])

    // Filter nodes for better performance - show clusters and high-importance nodes
    const filteredNodes = data.nodes.filter(node => 
      node.type === 'cluster' || 
      (node.type === 'keyword' && node.size > 5) ||
      (node.type === 'publication' && node.size > 3)
    ).slice(0, 200) // Limit to 200 nodes for performance

    const nodeIds = new Set(filteredNodes.map(n => n.id))
    const filteredLinks = data.links.filter(link => 
      nodeIds.has(typeof link.source === 'string' ? link.source : link.source.id) &&
      nodeIds.has(typeof link.target === 'string' ? link.target : link.target.id)
    )

    // Create force simulation
    const simulation = d3.forceSimulation<NetworkNode>(filteredNodes)
      .force("link", d3.forceLink<NetworkNode, NetworkLink>(filteredLinks)
        .id((d: NetworkNode) => d.id)
        .distance(80)
        .strength(0.3))
      .force("charge", d3.forceManyBody().strength(-300))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius(25))

    // Create links
    const links = container.selectAll(".link")
      .data(filteredLinks)
      .enter()
      .append("line")
      .attr("class", "link")
      .style("stroke", "#999")
      .style("stroke-opacity", 0.6)
      .style("stroke-width", (d: NetworkLink) => Math.sqrt(d.weight * 2))

    // Create nodes
    const nodes = container.selectAll(".node")
      .data(filteredNodes)
      .enter()
      .append("circle")
      .attr("class", "node")
      .attr("r", (d: NetworkNode) => d.type === 'cluster' ? Math.sqrt(d.size) * 2 + 15 : Math.sqrt(d.size) * 1.5 + 8)
      .style("fill", (d: NetworkNode) => colorScale(d.type))
      .style("stroke", "#fff")
      .style("stroke-width", 2)
      .style("cursor", "pointer")

    // Add labels
    const labels = container.selectAll(".label")
      .data(filteredNodes)
      .enter()
      .append("text")
      .attr("class", "label")
      .text((d: NetworkNode) => d.label)
      .style("font-size", "12px")
      .style("fill", "#333")
      .style("text-anchor", "middle")
      .style("pointer-events", "none")

    // Tooltip
    const tooltip = d3.select("body").append("div")
      .attr("class", "tooltip")
      .style("position", "absolute")
      .style("padding", "10px")
      .style("background", "rgba(0, 0, 0, 0.8)")
      .style("color", "white")
      .style("border-radius", "5px")
      .style("pointer-events", "none")
      .style("opacity", 0)

    // Add interactivity
    nodes
      .on("mouseover", function(event, d: NetworkNode) {
        d3.select(this).style("stroke", "#000").style("stroke-width", 3)
        
        // Highlight connected links and nodes
        links.style("stroke-opacity", (l: NetworkLink) => 
          (l.source as NetworkNode).id === d.id || (l.target as NetworkNode).id === d.id ? 1 : 0.1
        )
        
        tooltip.transition().duration(200).style("opacity", 1)
        tooltip.html(`
          <strong>${d.label}</strong><br/>
          Type: ${d.type}<br/>
          Size: ${d.size}${(d as any).keywords ? '<br/>Keywords: ' + (d as any).keywords.slice(0, 3).join(', ') : ''}
        `)
        .style("left", (event.pageX + 10) + "px")
        .style("top", (event.pageY - 10) + "px")
      })
      .on("mouseout", function() {
        d3.select(this).style("stroke", "#fff").style("stroke-width", 2)
        links.style("stroke-opacity", 0.6)
        tooltip.transition().duration(200).style("opacity", 0)
      })
      .call(d3.drag<SVGCircleElement, NetworkNode>()
        .on("start", (event, d) => {
          if (!event.active) simulation.alphaTarget(0.3).restart()
          d.fx = d.x
          d.fy = d.y
        })
        .on("drag", (event, d) => {
          d.fx = event.x
          d.fy = event.y
        })
        .on("end", (event, d) => {
          if (!event.active) simulation.alphaTarget(0)
          d.fx = null
          d.fy = null
        }))

    // Add zoom and pan
    const zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.1, 4])
      .on("zoom", (event) => {
        container.attr("transform", event.transform)
      })

    svg.call(zoom as any)

    // Update positions on simulation tick
    simulation.on("tick", () => {
      links
        .attr("x1", (d: any) => d.source.x)
        .attr("y1", (d: any) => d.source.y)
        .attr("x2", (d: any) => d.target.x)
        .attr("y2", (d: any) => d.target.y)

      nodes
        .attr("cx", (d: NetworkNode) => d.x!)
        .attr("cy", (d: NetworkNode) => d.y!)

      labels
        .attr("x", (d: NetworkNode) => d.x!)
        .attr("y", (d: NetworkNode) => d.y! + 4)
    })

    // Cleanup function
    return () => {
      tooltip.remove()
    }
  }

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height={400}>
        <CircularProgress />
        <Typography variant="body1" sx={{ ml: 2 }}>
          Loading knowledge graph...
        </Typography>
      </Box>
    )
  }

  if (error) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height={400}>
        <Typography variant="body1" color="error">
          Error loading knowledge graph: {error}
        </Typography>
      </Box>
    )
  }

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Interactive Network Visualization
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        🔵 Research Clusters • 🟢 Publications • 🟡 Keywords • 🔴 Categories
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        Drag nodes to explore • Hover for details • Scroll to zoom
      </Typography>
      <Typography variant="caption" color="text.secondary" gutterBottom>
        Showing filtered view for performance (top nodes only)
      </Typography>
      
      <Box 
        sx={{ 
          border: '1px solid #ddd', 
          borderRadius: 1, 
          overflow: 'hidden',
          mt: 2 
        }}
      >
        <svg ref={svgRef}></svg>
      </Box>
    </Box>
  )
}

export default KnowledgeGraphVisualization
