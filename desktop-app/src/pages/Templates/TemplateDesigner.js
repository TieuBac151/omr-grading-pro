import React, { useState, useRef } from 'react';
import { Stage, Layer, Rect, Circle, Text } from 'react-konva';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/Tabs';
import { 
  Ruler,
  Grid3X3,
  Magnet,
  Type,
  ImageIcon,
  QrCode,
  Barcode
} from 'lucide-react';

const TemplateDesigner = () => {
  const [elements, setElements] = useState([]);
  const [selectedTool, setSelectedTool] = useState('select');
  const [gridVisible, setGridVisible] = useState(true);
  const [snapEnabled, setSnapEnabled] = useState(true);
  const stageRef = useRef();

  const tools = [
    { id: 'select', name: 'Chọn', icon: null },
    { id: 'bubble', name: 'Bubble', icon: Circle },
    { id: 'text', name: 'Text', icon: Type },
    { id: 'image', name: 'Hình ảnh', icon: ImageIcon },
    { id: 'qr', name: 'QR Code', icon: QrCode },
    { id: 'barcode', name: 'Barcode', icon: Barcode }
  ];

  const addBubbleGrid = (rows, cols) => {
    const newElements = [];
    const bubbleSize = 20;
    const spacing = 25;
    
    for (let row = 0; row < rows; row++) {
      for (let col = 0; col < cols; col++) {
        newElements.push({
          id: `bubble-${row}-${col}`,
          type: 'bubble',
          x: 50 + col * spacing,
          y: 100 + row * spacing,
          width: bubbleSize,
          height: bubbleSize,
          question: row + 1,
          choice: String.fromCharCode(65 + col), // A, B, C, D...
          fill: '#ffffff',
          stroke: '#000000'
        });
      }
    }
    
    setElements(prev => [...prev, ...newElements]);
  };

  const handleStageClick = (e) => {
    if (selectedTool === 'bubble') {
      const pos = e.target.getStage().getPointerPosition();
      const newElement = {
        id: `element-${Date.now()}`,
        type: 'bubble',
        x: pos.x,
        y: pos.y,
        width: 20,
        height: 20,
        fill: '#ffffff',
        stroke: '#000000'
      };
      setElements(prev => [...prev, newElement]);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Thiết kế Template</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar */}
        <div className="lg:col-span-1 space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Công cụ</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-3 gap-2">
                {tools.map(tool => (
                  <Button
                    key={tool.id}
                    variant={selectedTool === tool.id ? 'default' : 'outline'}
                    className="h-16 flex flex-col"
                    onClick={() => setSelectedTool(tool.id)}
                  >
                    {tool.icon && <tool.icon className="h-5 w-5 mb-1" />}
                    <span className="text-xs">{tool.name}</span>
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Template chuẩn</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {[20, 40, 50, 60, 100].map(count => (
                <Button
                  key={count}
                  variant="outline"
                  className="w-full justify-start"
                  onClick={() => addBubbleGrid(count, 4)}
                >
                  {count} câu - 4 đáp án
                </Button>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Hiển thị</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm">Lưới</span>
                <Button
                  variant={gridVisible ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setGridVisible(!gridVisible)}
                >
                  <Grid3X3 className="h-4 w-4" />
                </Button>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Bắt dính</span>
                <Button
                  variant={snapEnabled ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setSnapEnabled(!snapEnabled)}
                >
                  <Magnet className="h-4 w-4" />
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Canvas */}
        <div className="lg:col-span-3">
          <Card>
            <CardHeader>
              <CardTitle>Canvas thiết kế</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="border rounded-lg bg-gray-50">
                <Stage
                  width={800}
                  height={1000}
                  ref={stageRef}
                  onClick={handleStageClick}
                >
                  <Layer>
                    {/* Grid */}
                    {gridVisible && (
                      <>
                        {Array.from({ length: 40 }).map((_, i) => (
                          <Rect
                            key={`grid-${i}`}
                            x={i * 20}
                            y={0}
                            width={1}
                            height={1000}
                            fill="#e5e7eb"
                          />
                        ))}
                        {Array.from({ length: 50 }).map((_, i) => (
                          <Rect
                            key={`grid-${i}`}
                            x={0}
                            y={i * 20}
                            width={800}
                            height={1}
                            fill="#e5e7eb"
                          />
                        ))}
                      </>
                    )}

                    {/* Elements */}
                    {elements.map(element => (
                      element.type === 'bubble' ? (
                        <Circle
                          key={element.id}
                          x={element.x}
                          y={element.y}
                          radius={element.width / 2}
                          fill={element.fill}
                          stroke={element.stroke}
                          strokeWidth={1}
                        />
                      ) : null
                    ))}
                  </Layer>
                </Stage>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default TemplateDesigner;