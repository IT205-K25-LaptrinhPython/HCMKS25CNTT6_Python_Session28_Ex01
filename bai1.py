# Sơ đồ cấu trúc kiến trúc (Class Hierarchy)
# Hệ thống tuân thủ mô hình phân cấp kế thừa từ lớp trừu tượng trung tâm, bảo đảm tính đa hình và đóng gói nghiêm ngặt:
# BaseEmployee (Abstract Base Class): Lớp nền tảng cấp cao nhất. Chứa các thuộc tính chung (mã nhân sự, họ tên, giờ làm), 
# các phương thức trừu tượng (calculate_salary, update_kpi) và nạp chồng toán tử (__add__, __lt__).
# Lecturer: Kế thừa BaseEmployee. Bổ sung thuộc tính teaching_slots và phương thức conduct_class(). Ghi đè cách tính 
# lương dựa trên số ca dạy.
# AdmissionStaff: Kế thừa BaseEmployee. Bổ sung thuộc tính revenue_generated và kpi_target. Ghi đè cách tính lương dựa 
# trên hoa hồng doanh số.
# HybridManager (Multiple Inheritance): Kế thừa đồng thời từ Lecturer và AdmissionStaff. Kết hợp cả hai phương pháp tính 
# lương và xử lý xung đột MRO một cách có hệ thống thông qua hàm super() kết hợp danh sách từ khóa (kwargs).

# Báo cáo kỹ thuật
# Cơ chế giải quyết xung đột bằng MRO (Method Resolution Order):
# Trong lớp HybridManager(Lecturer, AdmissionStaff), Python sử dụng thuật toán C3 Linearization để xác định thứ tự tìm 
# kiếm phương thức (MRO). Thứ tự sẽ là: HybridManager -> Lecturer -> AdmissionStaff -> BaseEmployee -> ABC -> object. 
# Khi gọi super().__init__(), Python sẽ truyền lần lượt các tham số khởi tạo qua từng lớp trong chuỗi MRO theo cơ chế 
# hợp tác kế thừa (Cooperative Multiple Inheritance), đảm bảo không lớp cha nào bị gọi hàm khởi tạo hai lần và mọi thuộc 
# tính của cả Giảng viên lẫn Tuyển sinh đều được thiết lập đầy đủ.
# Tính linh hoạt của Duck Typing trong thanh toán:
# Python là ngôn ngữ dynamically typed. Hàm execute_payroll(payment_service, employee, amount) không yêu cầu payment_service 
# phải kế thừa từ một Interface cố định nào. Miễn là đối tượng được truyền vào sở hữu phương thức transfer_salary() có cùng 
# chữ ký hàm (hành vi giống con vịt - "quacks like a duck"), hệ thống sẽ chấp nhận. Điều này giúp Rikkei Education dễ dàng 
# thêm MomoService hay VNPayService trong tương lai mà không phải sửa đổi hay thêm mã kế thừa phức tạp vào hệ thống Core HR hiện hữu.



from abc import ABC, abstractmethod

class BaseEmployee(ABC):
    company_name = "Rikkei Education"
    base_salary_rate = 3000000

    def __init__(self, emp_code, name, **kwargs):
        if not self.validate_employee_code(emp_code):
            raise ValueError("Mã nhân sự không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng RKE.")
        self.emp_code = emp_code
        self.name = name
        self.__working_hours = 0
        super().__init__(**kwargs)

    @property
    def working_hours(self):
        return self.__working_hours

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = " ".join(value.split()).upper()

    def _add_working_hours(self, hours):
        if hours <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        self.__working_hours += hours

    @abstractmethod
    def calculate_salary(self):
        pass

    @abstractmethod
    def update_kpi(self, progress):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseEmployee):
            return NotImplemented
        return self.working_hours + other.working_hours

    def __lt__(self, other):
        if not isinstance(other, BaseEmployee):
            return NotImplemented
        return self.working_hours < other.working_hours

    @staticmethod
    def validate_employee_code(emp_code):
        return isinstance(emp_code, str) and len(emp_code) == 10 and emp_code.startswith("RKE")

    @classmethod
    def update_base_salary_rate(cls, new_rate):
        if new_rate > 0:
            cls.base_salary_rate = new_rate


class Lecturer(BaseEmployee):
    def __init__(self, teaching_slots=0, **kwargs):
        self.teaching_slots = teaching_slots
        super().__init__(**kwargs)

    def calculate_salary(self):
        return (self.working_hours * self.base_salary_rate) + (self.teaching_slots * 500000)

    def update_kpi(self, progress):
        if progress <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        print(f"Cập nhật đánh giá giảng viên: Đạt {progress}% KPI")

    def conduct_class(self):
        self.teaching_slots += 1
        self._add_working_hours(2)


class AdmissionStaff(BaseEmployee):
    def __init__(self, revenue_generated=0, kpi_target=100000000, **kwargs):
        self.revenue_generated = revenue_generated
        self.kpi_target = kpi_target
        super().__init__(**kwargs)

    def calculate_salary(self):
        return (self.working_hours * self.base_salary_rate) + (self.revenue_generated * 0.05)

    def update_kpi(self, progress):
        if progress <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        self.revenue_generated += progress


class HybridManager(Lecturer, AdmissionStaff):
    def __init__(self, emp_code, name, teaching_slots=0, revenue_generated=0, kpi_target=100000000, **kwargs):
        super().__init__(emp_code=emp_code, name=name, teaching_slots=teaching_slots, 
                         revenue_generated=revenue_generated, kpi_target=kpi_target, **kwargs)

    def calculate_salary(self):
        base_salary = self.working_hours * self.base_salary_rate
        lecturer_bonus = self.teaching_slots * 500000
        admission_bonus = self.revenue_generated * 0.05
        return base_salary + lecturer_bonus + admission_bonus

    def update_kpi(self, progress):
        if progress <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        self.revenue_generated += progress


class VietcombankCorporateService:
    def transfer_salary(self, employee, amount):
        print("[Hệ thống VCB Corporate]: Đang kết nối tới cổng chi trả Rikkei...")
        print(f"Ngân hàng đối tác đã giải ngân thành công số tiền: {amount:,.0f} VND tới nhân sự {employee.emp_code}.")

class TechcombankCorporateService:
    def transfer_salary(self, employee, amount):
        print("[Techcombank F@st]: Xác thực giao dịch doanh nghiệp...")
        print(f"Ngân hàng đối tác đã giải ngân thành công số tiền: {amount:,.0f} VND tới nhân sự {employee.emp_code}.")

class InvalidPaymentService:
    pass

def execute_payroll(payment_service, employee, amount):
    try:
        payment_service.transfer_salary(employee, amount)
    except AttributeError:
        print("Cổng dịch vụ ngân hàng doanh nghiệp không hợp lệ hoặc chưa được liên kết liên thông kỹ thuật.")


def main():
    employees = []
    current_employee = None

    while True:
        print("\n===== RIKKEI EDUCATION HR SIMULATOR PRO =====")
        print("1. Tuyển dụng nhân sự mới")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Ghi nhận công nhật & Cập nhật KPI")
        print("4. Tổng hợp quỹ lương và ngân sách chi trả")
        print("5. Kiểm tra gộp giờ làm việc & So sánh hiệu suất")
        print("6. Giải ngân lương qua Cổng thanh toán đối tác")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ")

        match choice:
            case '1':
                print("\n--- CHỌN LOẠI NHÂN SỰ KHỞI TẠO ---")
                print("1. Lecturer (Giảng viên chuyên trách)")
                print("2. Admission Staff (Nhân viên Tuyển sinh)")
                print("3. Hybrid Manager (Quản lý kiêm Giảng dạy)")
                emp_type = input("Chọn loại nhân sự (1-3): ")
                emp_code = input("Nhập mã nhân sự 10 ký tự: ")
                
                try:
                    name = input("Nhập họ và tên: ")
                    match emp_type:
                        case '1':
                            emp = Lecturer(emp_code=emp_code, name=name)
                            print(f"Tuyển dụng Giảng viên thành công!\nTên nhân sự: {emp.name}")
                        case '2':
                            emp = AdmissionStaff(emp_code=emp_code, name=name)
                            print(f"Tuyển dụng Nhân viên Tuyển sinh thành công!\nTên nhân sự: {emp.name}")
                        case '3':
                            emp = HybridManager(emp_code=emp_code, name=name)
                            print(f"Tuyển dụng Hybrid Manager thành công!\nTên nhân sự: {emp.name}")
                        case _:
                            print("Lựa chọn không hợp lệ.")
                            continue
                    
                    employees.append(emp)
                    current_employee = emp
                except ValueError as e:
                    print(e)
                except TypeError as e:
                    print(f"Lỗi khởi tạo cấu trúc: {e}")

            case '2':
                if not current_employee:
                    print("Chưa có nhân sự nào được chọn.")
                    continue
                print("\n--- THÔNG TIN NHÂN SỰ HIỆN TẠI ---")
                print(f"Loại nhân sự: {current_employee.__class__.__name__}")
                print(f"Tổ chức: {current_employee.company_name}")
                print(f"Mã nhân sự: {current_employee.emp_code}")
                print(f"Họ và tên: {current_employee.name}")
                print(f"Số giờ làm việc: {current_employee.working_hours} giờ")
                
                if hasattr(current_employee, 'teaching_slots'):
                    print(f"Số ca đã dạy: {current_employee.teaching_slots} ca")
                if hasattr(current_employee, 'revenue_generated'):
                    print(f"Doanh số mang về: {current_employee.revenue_generated:,.0f} VND")
                
                print("\n[Hệ thống] Thứ tự MRO của class này:")
                for cls in current_employee.__class__.__mro__:
                    print(f" -> {cls.__name__}")

            case '3':
                if not current_employee:
                    print("Chưa có nhân sự nào được chọn.")
                    continue
                print("\n--- GHI NHẬN CÔNG NHẬT & HIỆU SUẤT ---")
                print("1. Ghi nhận tham gia đứng lớp (Chỉ dành cho Giảng viên/Hybrid)")
                print("2. Cập nhật tiến độ KPI / Doanh số")
                task = input("Chọn tác vụ (1-2): ")

                try:
                    match task:
                        case '1':
                            if hasattr(current_employee, 'conduct_class'):
                                current_employee.conduct_class()
                                print("\nGhi nhận thành công! Thầy/Cô đã hoàn thành thêm 1 ca dạy.")
                                print(f"Số ca dạy hiện tại: {current_employee.teaching_slots} ca.")
                                print("Số giờ làm việc tích lũy: +2 giờ.")
                            else:
                                print("Nhân sự này không có chức năng đứng lớp.")
                        case '2':
                            val = float(input("Nhập giá trị hiệu suất / doanh số mới: "))
                            current_employee.update_kpi(val)
                            print("\nCập nhật KPI thành công!")
                            if hasattr(current_employee, 'revenue_generated'):
                                print(f"Doanh số tích lũy mới: {current_employee.revenue_generated:,.0f} VND.")
                        case _:
                            print("Tác vụ không hợp lệ.")
                except ValueError as e:
                    print(f"Lỗi bẫy dữ liệu: {e}")

            case '4':
                if not current_employee:
                    print("Chưa có nhân sự nào được chọn.")
                    continue
                print("\n--- CHI TIẾT QUỸ LƯƠNG NHÂN SỰ ---")
                print(f"Nhân sự: {current_employee.name} (Loại: {current_employee.__class__.__name__})")
                print(f"Mức lương cơ sở hệ thống: {current_employee.base_salary_rate:,.0f} VND")
                print(f"Số giờ làm việc tích lũy: {current_employee.working_hours} giờ")
                
                base = current_employee.working_hours * current_employee.base_salary_rate
                print(f"Lương cứng tính theo giờ: {base:,.0f} VND")
                
                total_salary = current_employee.calculate_salary()
                bonus = total_salary - base
                print(f"Phụ cấp/Hoa hồng tích hợp: {bonus:,.0f} VND")
                print(f"Tổng lương thực nhận tháng này: {total_salary:,.0f} VND")

            case '5':
                if len(employees) < 2:
                    print("Cần ít nhất 2 nhân sự trong hệ thống để so sánh.")
                    continue
                print("\n--- ĐỒNG BỘ & SO SÁNH GIỜ CÔNG (OPERATOR OVERLOADING) ---")
                print(f"Nhân sự hiện tại (A): {current_employee.name} (Giờ công: {current_employee.working_hours} giờ)")
                
                print("Danh sách đối ứng:")
                for i, emp in enumerate(employees):
                    if emp != current_employee:
                        print(f"[{i}] {emp.emp_code} ({emp.name} - Giờ công: {emp.working_hours} giờ)")
                
                idx = int(input("Chọn ID nhân sự đối ứng (B): "))
                other_emp = employees[idx]
                
                if current_employee < other_emp:
                    print("\n[Kết quả So sánh (__lt__)]: Giờ công cống hiến của nhân sự A ÍT HƠN nhân sự B.")
                else:
                    print("\n[Kết quả So sánh (__lt__)]: Giờ công cống hiến của nhân sự A KHÔNG ÍT HƠN nhân sự B.")
                    
                total_hours = current_employee + other_emp
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng số giờ làm việc của cả 2 nhân sự là: {total_hours} giờ.")

            case '6':
                if not current_employee:
                    print("Chưa có nhân sự nào được chọn.")
                    continue
                print("\n--- CHI TRẢ LƯƠNG QUA CỔNG ĐỐI TÁC TRUNG GIAN ---")
                print("1. Chi trả qua tài khoản Doanh nghiệp Vietcombank")
                print("2. Chi trả qua tài khoản Doanh nghiệp Techcombank")
                print("3. Cổng lỗi (Test Duck Typing Edge Case)")
                bank_choice = input("Chọn cổng ngân hàng (1-3): ")
                
                amount = current_employee.calculate_salary()
                
                match bank_choice:
                    case '1':
                        service = VietcombankCorporateService()
                    case '2':
                        service = TechcombankCorporateService()
                    case _:
                        service = InvalidPaymentService()
                    
                print("\nXác thực đối tác bằng Duck Typing...")
                execute_payroll(service, current_employee, amount)

            case '7':
                print("Cảm ơn đã sử dụng hệ thống Quản lý Nhân sự Rikkei Education Pro!")
                break
            
            case _:
                print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1-7.")

if __name__ == "__main__":
    main()