## 1. การออกแบบสถาปัตยกรรม (Architecture Design)

```mermaid
graph TD
    subgraph "Frontend (React + Vite)"
        A["App Component"] --> B["Timeline Component"]
        B --> C["ActivityCard Component"]
        C --> D["DetailModal Component"]
    end
    subgraph "Data Layer"
        E["Mock Data (JSON)"] --> B
    end
```

## 2. รายละเอียดเทคโนโลยี (Technology Description)
- **Frontend**: React@18 + Tailwind CSS + Vite
- **State Management**: Zustand (สำหรับจัดการสถานะการเปิด/ปิด Modal และข้อมูลกิจกรรมที่เลือก)
- **Icons**: Lucide React
- **Animations**: Framer Motion (สำหรับ Timeline และ Modal transition)

## 3. การกำหนดเส้นทาง (Route Definitions)
| เส้นทาง (Route) | วัตถุประสงค์ |
|-------|---------|
| / | หน้าหลักที่แสดง Timeline และรายละเอียดทั้งหมด (Single Page Application) |

## 4. โครงสร้างข้อมูล (Data Model)

### 4.1 รูปแบบข้อมูลกิจกรรม (Activity Data Structure)
```typescript
interface Activity {
  id: string;
  thumbnail: string;
  date: string;
  title: string;
  context: string; // ภาพนี้คืออะไร
  what: string;    // ประชุม/ทำอะไร
  where: string;   // ที่ไหน
  how: string;     // อย่างไร/บทบาท
}
```

### 4.2 ข้อมูลจำลอง (Mock Data)
จะสร้างไฟล์ `src/data/activities.json` เพื่อเก็บข้อมูลเริ่มต้น 3-4 รายการตามที่ผู้ใช้ต้องการ
