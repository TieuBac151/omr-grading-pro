import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/Tabs';
import { 
  Upload, 
  FileText, 
  Smartphone, 
  RotateCcw,
  CheckCircle 
} from 'lucide-react';
import toast from 'react-hot-toast';

const GradingInterface = () => {
  const [activeTab, setActiveTab] = useState('image');
  const [processing, setProcessing] = useState(false);
  const [processedResults, setProcessedResults] = useState([]);

  // Image dropzone
  const onImageDrop = useCallback((acceptedFiles) => {
    processImages(acceptedFiles);
  }, []);

  const { getRootProps: getImageRootProps, getInputProps: getImageInputProps, isDragActive: isImageDragActive } = 
    useDropzone({ 
      onDrop: onImageDrop, 
      accept: {'image/*': ['.jpeg', '.jpg', '.png']},
      multiple: true 
    });

  // PDF dropzone
  const onPdfDrop = useCallback((acceptedFiles) => {
    processPDF(acceptedFiles[0]);
  }, []);

  const { getRootProps: getPdfRootProps, getInputProps: getPdfInputProps, isDragActive: isPdfDragActive } = 
    useDropzone({ 
      onDrop: onPdfDrop, 
      accept: {'application/pdf': ['.pdf']},
      multiple: false 
    });

  const processImages = async (files) => {
    setProcessing(true);
    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('images', file);
      });

      const response = await fetch('http://localhost:8000/api/v1/grade/from-image', {
        method: 'POST',
        body: formData,
      });

      const results = await response.json();
      setProcessedResults(prev => [...prev, ...results]);
      toast.success(`Đã xử lý ${files.length} ảnh thành công`);
    } catch (error) {
      toast.error('Lỗi khi xử lý ảnh');
    } finally {
      setProcessing(false);
    }
  };

  const processPDF = async (file) => {
    setProcessing(true);
    try {
      const formData = new FormData();
      formData.append('pdf', file);

      const response = await fetch('http://localhost:8000/api/v1/grade/from-pdf', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();
      toast.success('PDF đã được thêm vào hàng đợi xử lý');
    } catch (error) {
      toast.error('Lỗi khi xử lý PDF');
    } finally {
      setProcessing(false);
    }
  };

  const DropzoneArea = ({ getRootProps, getInputProps, isDragActive, icon: Icon, title, description }) => (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
        isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400'
      }`}
    >
      <input {...getInputProps()} />
      <Icon className="mx-auto h-12 w-12 text-gray-400" />
      <p className="mt-4 text-lg font-medium text-gray-900">{title}</p>
      <p className="mt-2 text-sm text-gray-600">{description}</p>
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Chấm Bài</h1>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="image">
            <Upload className="w-4 h-4 mr-2" />
            Từ Ảnh
          </TabsTrigger>
          <TabsTrigger value="pdf">
            <FileText className="w-4 h-4 mr-2" />
            Từ PDF/ADF
          </TabsTrigger>
          <TabsTrigger value="mobile">
            <Smartphone className="w-4 h-4 mr-2" />
            Mobile Upload
          </TabsTrigger>
        </TabsList>

        <TabsContent value="image">
          <Card>
            <CardHeader>
              <CardTitle>Chấm bài từ ảnh</CardTitle>
            </CardHeader>
            <CardContent>
              <DropzoneArea
                getRootProps={getImageRootProps}
                getInputProps={getImageInputProps}
                isDragActive={isImageDragActive}
                icon={Upload}
                title="Kéo thả ảnh vào đây"
                description="Hỗ trợ JPG, PNG. Tự động detect viền giấy và làm thẳng ảnh."
              />
              
              {processedResults.length > 0 && (
                <div className="mt-6">
                  <h3 className="text-lg font-semibold mb-4">Kết quả đã xử lý</h3>
                  <div className="space-y-3">
                    {processedResults.map((result, index) => (
                      <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                        <div className="flex items-center">
                          <CheckCircle className="h-5 w-5 text-green-500 mr-3" />
                          <span>Bài {index + 1}</span>
                        </div>
                        <div className="text-right">
                          <p className="font-semibold">Điểm: {result.score}/10</p>
                          <p className="text-sm text-gray-600">Độ tin cậy: {(result.confidence * 100).toFixed(1)}%</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="pdf">
          <Card>
            <CardHeader>
              <CardTitle>Chấm bài từ PDF/ADF</CardTitle>
            </CardHeader>
            <CardContent>
              <DropzoneArea
                getRootProps={getPdfRootProps}
                getInputProps={getPdfInputProps}
                isDragActive={isPdfDragActive}
                icon={FileText}
                title="Kéo thả PDF vào đây"
                description="Hỗ trợ file PDF 10-500 trang. Tự động tách trang và xếp hàng đợi."
              />
              
              <div className="mt-6">
                <h3 className="text-lg font-semibold mb-4">Hàng đợi xử lý</h3>
                <div className="space-y-2">
                  {/* Queue items will be displayed here */}
                  <p className="text-gray-500 text-center py-4">Chưa có file trong hàng đợi</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="mobile">
          <Card>
            <CardHeader>
              <CardTitle>Mobile Upload</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-center p-8">
                <Smartphone className="mx-auto h-16 w-16 text-gray-400" />
                <h3 className="mt-4 text-lg font-medium">Kết nối với Mobile App</h3>
                <p className="mt-2 text-sm text-gray-600">
                  Sử dụng ứng dụng di động để chụp ảnh và gửi về máy tính tự động
                </p>
                <Button className="mt-4">
                  Hiển thị mã kết nối
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default GradingInterface;