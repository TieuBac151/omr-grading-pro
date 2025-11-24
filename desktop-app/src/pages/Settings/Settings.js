import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { 
  Save,
  User,
  School,
  Database,
  Scan,
  Globe,
  Shield,
  Bell,
  Palette
} from 'lucide-react';
import ApiClient from '../../services/api';
import toast from 'react-hot-toast';

const Settings = () => {
  const [teacher, setTeacher] = useState(null);
  const [activeTab, setActiveTab] = useState('profile');
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    profile: {},
    school: {},
    scanner: {},
    system: {}
  });

  useEffect(() => {
    loadTeacherProfile();
  }, []);

  const loadTeacherProfile = async () => {
    try {
      const teacherData = await ApiClient.getCurrentTeacher();
      setTeacher(teacherData);
      setFormData(prev => ({
        ...prev,
        profile: {
          name: teacherData.name,
          email: teacherData.email,
          phone: '',
          address: ''
        }
      }));
    } catch (error) {
      toast.error('Lỗi khi tải thông tin giáo viên');
    }
  };

  const handleSave = async (section) => {
    try {
      setLoading(true);
      // Implement save logic based on section
      toast.success(`Đã cập nhật cài đặt ${section}`);
    } catch (error) {
      toast.error('Lỗi khi cập nhật cài đặt');
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'profile', name: 'Hồ sơ', icon: User },
    { id: 'school', name: 'Trường học', icon: School },
    { id: 'scanner', name: 'Máy quét', icon: Scan },
    { id: 'system', name: 'Hệ thống', icon: Database },
    { id: 'privacy', name: 'Bảo mật', icon: Shield },
    { id: 'notifications', name: 'Thông báo', icon: Bell },
    { id: 'appearance', name: 'Giao diện', icon: Palette },
  ];

  const ProfileSettings = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Họ và tên
          </label>
          <input
            type="text"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            value={formData.profile.name || ''}
            onChange={(e) => setFormData(prev => ({
              ...prev,
              profile: { ...prev.profile, name: e.target.value }
            }))}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Email
          </label>
          <input
            type="email"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            value={formData.profile.email || ''}
            onChange={(e) => setFormData(prev => ({
              ...prev,
              profile: { ...prev.profile, email: e.target.value }
            }))}
          />
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Số điện thoại
          </label>
          <input
            type="tel"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            value={formData.profile.phone || ''}
            onChange={(e) => setFormData(prev => ({
              ...prev,
              profile: { ...prev.profile, phone: e.target.value }
            }))}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Địa chỉ
          </label>
          <input
            type="text"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            value={formData.profile.address || ''}
            onChange={(e) => setFormData(prev => ({
              ...prev,
              profile: { ...prev.profile, address: e.target.value }
            }))}
          />
        </div>
      </div>
      
      <Button 
        onClick={() => handleSave('profile')}
        loading={loading}
        className="flex items-center"
      >
        <Save className="w-4 h-4 mr-2" />
        Lưu thay đổi
      </Button>
    </div>
  );

  const ScannerSettings = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Loại máy quét
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="twain">TWAIN</option>
            <option value="wia">WIA</option>
            <option value="auto">Tự động phát hiện</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Độ phân giải (DPI)
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="150">150 DPI</option>
            <option value="200">200 DPI</option>
            <option value="300" selected>300 DPI</option>
            <option value="400">400 DPI</option>
          </select>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Chế độ quét
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="color">Màu</option>
            <option value="grayscale" selected>Trắng đen</option>
            <option value="lineart">Line art</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Tự động detect ADF
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="true">Bật</option>
            <option value="false">Tắt</option>
          </select>
        </div>
      </div>

      <div className="bg-gray-50 p-4 rounded-lg">
        <h4 className="font-medium text-gray-900 mb-2">Kiểm tra máy quét</h4>
        <p className="text-sm text-gray-600 mb-3">
          Kiểm tra kết nối và cài đặt máy quét
        </p>
        <Button variant="outline" size="sm">
          Kiểm tra ngay
        </Button>
      </div>
      
      <Button 
        onClick={() => handleSave('scanner')}
        loading={loading}
        className="flex items-center"
      >
        <Save className="w-4 h-4 mr-2" />
        Lưu cài đặt máy quét
      </Button>
    </div>
  );

  const SystemSettings = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Ngôn ngữ
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="vi">Tiếng Việt</option>
            <option value="en">English</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Đơn vị điểm số
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="10">Thang điểm 10</option>
            <option value="100">Thang điểm 100</option>
          </select>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Tự động sao lưu
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="daily">Hàng ngày</option>
            <option value="weekly" selected>Hàng tuần</option>
            <option value="monthly">Hàng tháng</option>
            <option value="never">Không tự động</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Độ tin cậy tối thiểu
          </label>
          <select className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500">
            <option value="0.6">60%</option>
            <option value="0.7" selected>70%</option>
            <option value="0.8">80%</option>
            <option value="0.9">90%</option>
          </select>
        </div>
      </div>

      <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
        <h4 className="font-medium text-blue-900 mb-2">Quản lý dữ liệu</h4>
        <div className="flex space-x-3">
          <Button variant="outline" size="sm">
            Sao lưu dữ liệu
          </Button>
          <Button variant="outline" size="sm">
            Khôi phục dữ liệu
          </Button>
          <Button variant="outline" size="sm" className="text-red-600 border-red-200 hover:bg-red-50">
            Xóa dữ liệu
          </Button>
        </div>
      </div>
      
      <Button 
        onClick={() => handleSave('system')}
        loading={loading}
        className="flex items-center"
      >
        <Save className="w-4 h-4 mr-2" />
        Lưu cài đặt hệ thống
      </Button>
    </div>
  );

  const renderContent = () => {
    switch (activeTab) {
      case 'profile':
        return <ProfileSettings />;
      case 'scanner':
        return <ScannerSettings />;
      case 'system':
        return <SystemSettings />;
      default:
        return (
          <div className="text-center py-12 text-gray-500">
            <p>Nội dung đang được phát triển</p>
          </div>
        );
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Thiết Lập Hệ Thống</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar */}
        <div className="lg:col-span-1">
          <Card>
            <CardContent className="p-4">
              <nav className="space-y-1">
                {tabs.map((tab) => {
                  const Icon = tab.icon;
                  return (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id)}
                      className={`w-full flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                        activeTab === tab.id
                          ? 'bg-blue-100 text-blue-700'
                          : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                      }`}
                    >
                      <Icon className="flex-shrink-0 w-4 h-4 mr-3" />
                      {tab.name}
                    </button>
                  );
                })}
              </nav>
            </CardContent>
          </Card>
        </div>

        {/* Content */}
        <div className="lg:col-span-3">
          <Card>
            <CardHeader>
              <CardTitle>
                {tabs.find(tab => tab.id === activeTab)?.name}
              </CardTitle>
              <CardDescription>
                {activeTab === 'profile' && 'Quản lý thông tin cá nhân và tài khoản'}
                {activeTab === 'scanner' && 'Cấu hình máy quét và thiết bị đầu vào'}
                {activeTab === 'system' && 'Cài đặt hệ thống và tùy chọn ứng dụng'}
              </CardDescription>
            </CardHeader>
            <CardContent>
              {renderContent()}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Settings;