import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { 
  Users, 
  Plus, 
  Download, 
  Upload, 
  Edit3, 
  Trash2,
  Search,
  MoreVertical
} from 'lucide-react';
import ApiClient from '../../services/api';
import toast from 'react-hot-toast';

const ClassManagement = () => {
  const [classes, setClasses] = useState([]);
  const [students, setStudents] = useState([]);
  const [selectedClass, setSelectedClass] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadClasses();
  }, []);

  useEffect(() => {
    if (selectedClass) {
      loadStudents(selectedClass.id);
    }
  }, [selectedClass]);

  const loadClasses = async () => {
    try {
      setLoading(true);
      const classesData = await ApiClient.getClasses();
      setClasses(classesData);
      if (classesData.length > 0 && !selectedClass) {
        setSelectedClass(classesData[0]);
      }
    } catch (error) {
      toast.error('Lỗi khi tải danh sách lớp học');
    } finally {
      setLoading(false);
    }
  };

  const loadStudents = async (classId) => {
    try {
      const studentsData = await ApiClient.getStudents(classId);
      setStudents(studentsData);
    } catch (error) {
      toast.error('Lỗi khi tải danh sách học sinh');
    }
  };

  const handleImportExcel = async (file, classId = null) => {
    try {
      const result = await ApiClient.importStudentsExcel(file, classId);
      toast.success(`Import thành công ${result.message}`);
      setShowImportModal(false);
      if (selectedClass) {
        loadStudents(selectedClass.id);
      }
    } catch (error) {
      toast.error('Lỗi khi import file Excel');
    }
  };

  const filteredStudents = students.filter(student =>
    student.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    student.student_code.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const ClassList = () => (
    <Card>
      <CardHeader>
        <CardTitle>Danh sách lớp học</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-2 max-h-96 overflow-y-auto">
          {classes.map((classItem) => (
            <div
              key={classItem.id}
              className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                selectedClass?.id === classItem.id
                  ? 'bg-blue-50 border-blue-200'
                  : 'hover:bg-gray-50'
              }`}
              onClick={() => setSelectedClass(classItem)}
            >
              <div className="flex justify-between items-start">
                <div>
                  <p className="font-semibold text-gray-900">{classItem.name}</p>
                  <p className="text-sm text-gray-600">
                    {classItem.grade} • {classItem.academic_year}
                  </p>
                </div>
                <button className="p-1 hover:bg-gray-100 rounded">
                  <MoreVertical className="w-4 h-4 text-gray-400" />
                </button>
              </div>
              <div className="flex items-center mt-2 text-sm text-gray-500">
                <Users className="w-4 h-4 mr-1" />
                <span>
                  {students.filter(s => s.class_id === classItem.id).length} học sinh
                </span>
              </div>
            </div>
          ))}
          
          {classes.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              <Users className="w-12 h-12 mx-auto mb-3 text-gray-300" />
              <p>Chưa có lớp học nào</p>
              <Button 
                onClick={() => setShowCreateModal(true)}
                className="mt-3"
              >
                <Plus className="w-4 h-4 mr-2" />
                Tạo lớp đầu tiên
              </Button>
            </div>
          )}
        </div>
        
        <Button 
          onClick={() => setShowCreateModal(true)}
          className="w-full mt-4"
        >
          <Plus className="w-4 h-4 mr-2" />
          Thêm lớp mới
        </Button>
      </CardContent>
    </Card>
  );

  const StudentList = () => (
    <Card>
      <CardHeader>
        <div className="flex justify-between items-center">
          <CardTitle>
            {selectedClass ? `Học sinh - ${selectedClass.name}` : 'Chọn lớp học'}
          </CardTitle>
          {selectedClass && (
            <div className="flex space-x-2">
              <Button 
                variant="outline" 
                size="sm"
                onClick={() => setShowImportModal(true)}
              >
                <Upload className="w-4 h-4 mr-2" />
                Import Excel
              </Button>
              <Button 
                variant="outline" 
                size="sm"
                onClick={() => {/* Export functionality */}}
              >
                <Download className="w-4 h-4 mr-2" />
                Export
              </Button>
            </div>
          )}
        </div>
      </CardHeader>
      <CardContent>
        {selectedClass ? (
          <>
            {/* Search bar */}
            <div className="relative mb-4">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Tìm kiếm học sinh..."
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>

            {/* Students table */}
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Mã HS</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Họ và tên</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Email</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-900">Thao tác</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredStudents.map((student) => (
                    <tr key={student.id} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-3 px-4 text-gray-900 font-mono">{student.student_code}</td>
                      <td className="py-3 px-4 text-gray-900">{student.name}</td>
                      <td className="py-3 px-4 text-gray-600">{student.email || '-'}</td>
                      <td className="py-3 px-4">
                        <div className="flex space-x-2">
                          <button className="p-1 text-blue-600 hover:text-blue-800">
                            <Edit3 className="w-4 h-4" />
                          </button>
                          <button className="p-1 text-red-600 hover:text-red-800">
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              
              {filteredStudents.length === 0 && (
                <div className="text-center py-8 text-gray-500">
                  {searchTerm ? 'Không tìm thấy học sinh nào' : 'Chưa có học sinh nào trong lớp'}
                  {!searchTerm && (
                    <Button 
                      onClick={() => setShowImportModal(true)}
                      variant="outline"
                      className="mt-3"
                    >
                      <Upload className="w-4 h-4 mr-2" />
                      Import học sinh từ Excel
                    </Button>
                  )}
                </div>
              )}
            </div>
          </>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <Users className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>Vui lòng chọn một lớp học để xem danh sách học sinh</p>
          </div>
        )}
      </CardContent>
    </Card>
  );

  const CreateClassModal = () => (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">Tạo lớp học mới</h3>
        <form className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Tên lớp
            </label>
            <input
              type="text"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="VD: 10A1, 11B2..."
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Khối
            </label>
            <input
              type="text"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="VD: 10, 11, 12..."
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Năm học
            </label>
            <input
              type="text"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="VD: 2023-2024"
            />
          </div>
          <div className="flex justify-end space-x-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={() => setShowCreateModal(false)}
            >
              Hủy
            </Button>
            <Button type="submit">
              Tạo lớp
            </Button>
          </div>
        </form>
      </div>
    </div>
  );

  const ImportExcelModal = () => (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md">
        <h3 className="text-lg font-semibold mb-4">Import học sinh từ Excel</h3>
        <div className="space-y-4">
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
            <Upload className="w-12 h-12 text-gray-400 mx-auto mb-3" />
            <p className="text-sm text-gray-600 mb-2">
              Kéo thả file Excel vào đây hoặc click để chọn
            </p>
            <p className="text-xs text-gray-500">
              Hỗ trợ file .xlsx, .xls với các cột: student_uid, name, student_code, email
            </p>
            <input
              type="file"
              accept=".xlsx,.xls"
              className="hidden"
              id="excel-file"
              onChange={(e) => {
                const file = e.target.files[0];
                if (file) {
                  handleImportExcel(file, selectedClass?.id);
                }
              }}
            />
            <Button
              variant="outline"
              className="mt-3"
              onClick={() => document.getElementById('excel-file').click()}
            >
              Chọn file
            </Button>
          </div>
          <div className="flex justify-end space-x-3 pt-4">
            <Button
              variant="outline"
              onClick={() => setShowImportModal(false)}
            >
              Hủy
            </Button>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Quản Lý Lớp Học</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Class list - 1/3 width */}
        <div className="lg:col-span-1">
          <ClassList />
        </div>

        {/* Student list - 2/3 width */}
        <div className="lg:col-span-2">
          <StudentList />
        </div>
      </div>

      {/* Modals */}
      {showCreateModal && <CreateClassModal />}
      {showImportModal && <ImportExcelModal />}
    </div>
  );
};

export default ClassManagement;