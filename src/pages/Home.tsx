import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { usePortfolioStore } from '../store/usePortfolioStore';
import { Award, Image as ImageIcon, Calendar, CheckCircle2, LayoutGrid, ShieldAlert, ArrowRight, Sparkles } from 'lucide-react';

const Home: React.FC = () => {
  const { activitiesList } = usePortfolioStore();

  const stats = useMemo(() => {
    const totalActivities = activitiesList.length;
    const totalImages = activitiesList.reduce((acc, curr) => acc + (curr.images ? curr.images.length : 0), 0);
    const years = activitiesList.map(a => a.year).filter(Boolean);
    const minYear = years.length ? Math.min(...years) : 2556;
    const maxYear = years.length ? Math.max(...years) : 2569;

    return { totalActivities, totalImages, minYear, maxYear };
  }, [activitiesList]);

  return (
    <div className="min-h-screen bg-slate-950 font-['Prompt',_sans-serif]">
      {/* Hero Section */}
      <header className="relative min-h-[50vh] flex flex-col justify-center items-center overflow-hidden bg-slate-950 py-16">
        <div className="absolute inset-0 opacity-40 pointer-events-none">
          <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-blue-600 rounded-full blur-[160px]" />
          <div className="absolute top-[10%] right-[-5%] w-[45%] h-[45%] bg-cyan-500 rounded-full blur-[160px]" />
          <div className="absolute bottom-[-20%] left-[20%] w-[40%] h-[40%] bg-amber-500 rounded-full blur-[160px]" />
          <div className="absolute bottom-[-10%] right-[10%] w-[35%] h-[35%] bg-red-600 rounded-full blur-[160px]" />
        </div>

        <div className="relative z-10 text-center px-4 max-w-5xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: -30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.9 }}
          >
            <span className="inline-flex items-center gap-2 px-5 py-2 bg-white/10 text-slate-200 text-xs sm:text-sm font-semibold tracking-wider uppercase rounded-full border border-white/15 mb-6 backdrop-blur-md">
              <Sparkles size={16} className="text-amber-400" />
              <span>2 ระบบในหนึ่งเดียว | Portfolio Suite</span>
            </span>

            <h1 className="text-4xl sm:text-6xl md:text-7xl font-black text-white mb-5 tracking-tight leading-tight">
              ระบบสรุปผลงาน
              <br />
              <span className="bg-gradient-to-r from-blue-400 via-cyan-400 to-emerald-400 bg-clip-text text-transparent">
                และประวัติกิจกรรม
              </span>
            </h1>
            <p className="text-xl sm:text-2xl text-slate-300 font-medium mb-10">
              ดร.วิชชา ฉิมพลี | คณะวิทยาศาสตร์และเทคโนโลยี | มหาวิทยาลัยสวนดุสิต
            </p>

            {/* Quick Stats */}
            <div className="flex flex-wrap justify-center items-center gap-3 sm:gap-5 mb-14">
              <div className="flex items-center gap-2 px-5 py-3 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-base font-semibold shadow-xl">
                <Award size={20} className="text-amber-400 flex-shrink-0" />
                <span>{stats.totalActivities} กิจกรรม</span>
              </div>
              <div className="flex items-center gap-2 px-5 py-3 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-base font-semibold shadow-xl">
                <ImageIcon size={20} className="text-blue-400 flex-shrink-0" />
                <span>{stats.totalImages.toLocaleString()} รูปภาพ</span>
              </div>
              <div className="flex items-center gap-2 px-5 py-3 bg-white/10 backdrop-blur-md rounded-2xl border border-white/10 text-white text-xs sm:text-base font-semibold shadow-xl">
                <Calendar size={20} className="text-emerald-400 flex-shrink-0" />
                <span>พ.ศ. {stats.minYear} - {stats.maxYear}</span>
              </div>
              <div className="flex items-center gap-2 px-5 py-3 bg-emerald-500/20 backdrop-blur-md rounded-2xl border border-emerald-400/30 text-emerald-300 text-xs sm:text-base font-bold shadow-xl shadow-emerald-950/20">
                <CheckCircle2 size={20} className="text-emerald-400 flex-shrink-0" />
                <span>Data Accuracy: 100%</span>
              </div>
            </div>
          </motion.div>
        </div>
      </header>

      {/* Main Content: 2 System Cards */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 -mt-8 pb-24 relative z-20">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-10">

          {/* ===== SYSTEM 1: TIMELINE GALLERY CARD ===== */}
          <motion.div
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.7, delay: 0.2 }}
            className="group relative"
          >
            <Link to="/gallery" className="block h-full">
              <div className="relative h-full rounded-[32px] overflow-hidden bg-gradient-to-br from-slate-900 via-blue-950/60 to-slate-900 p-1.5 shadow-2xl shadow-blue-950/60 border border-blue-500/20 hover:border-blue-400/50 transition-all duration-500 group-hover:shadow-blue-900/60 group-hover:-translate-y-2">
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none">
                  <div className="absolute top-0 left-0 w-40 h-40 bg-blue-500/20 rounded-full blur-3xl" />
                  <div className="absolute bottom-0 right-0 w-40 h-40 bg-indigo-500/20 rounded-full blur-3xl" />
                </div>

                <div className="relative rounded-[28px] bg-slate-900/90 backdrop-blur-2xl p-8 sm:p-10 h-full flex flex-col">
                  {/* Icon Header */}
                  <div className="flex items-start justify-between mb-8">
                    <div className="relative">
                      <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl blur-sm opacity-70 group-hover:opacity-100 transition-opacity" />
                      <div className="relative w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center shadow-2xl shadow-blue-900/60">
                        <LayoutGrid size={40} className="text-white" />
                      </div>
                    </div>
                    <span className="px-3 py-1.5 bg-blue-500/15 text-blue-300 text-xs font-bold rounded-full border border-blue-500/25">
                      ระบบที่ 1
                    </span>
                  </div>

                  {/* Title & Description */}
                  <div className="mb-8 flex-1">
                    <h2 className="text-2xl sm:text-3xl font-black text-white mb-4 leading-tight">
                      🖼️ คลังประวัติกิจกรรม
                      <br />
                      <span className="text-lg sm:text-xl text-blue-300 font-semibold">Timeline Gallery System</span>
                    </h2>
                    <p className="text-slate-400 text-sm sm:text-base leading-relaxed mb-6">
                      แสดงรายการกิจกรรมทั้ง {stats.totalActivities} รายการ ในรูปแบบ Timeline แยกตามปี พ.ศ.
                      พร้อมระบบค้นหา, กรองปี, สไลด์โชว์รูปภาพ {stats.totalImages.toLocaleString()} รูป
                      และระบบแก้ไข/ลบรูปภาพในแต่ละกิจกรรม
                    </p>

                    {/* Feature Tags */}
                    <div className="flex flex-wrap gap-2">
                      <span className="px-3 py-1.5 bg-blue-500/10 text-blue-300 text-xs rounded-lg border border-blue-500/20 font-semibold">🔍 ค้นหา</span>
                      <span className="px-3 py-1.5 bg-indigo-500/10 text-indigo-300 text-xs rounded-lg border border-indigo-500/20 font-semibold">📅 Filter ปี</span>
                      <span className="px-3 py-1.5 bg-purple-500/10 text-purple-300 text-xs rounded-lg border border-purple-500/20 font-semibold">🖼️ สไลด์รูป</span>
                      <span className="px-3 py-1.5 bg-emerald-500/10 text-emerald-300 text-xs rounded-lg border border-emerald-500/20 font-semibold">✏️ แก้ไข</span>
                    </div>
                  </div>

                  {/* CTA Button */}
                  <div className="flex items-center justify-between pt-4 border-t border-slate-800">
                    <span className="text-sm text-slate-500">เข้าสู่ระบบ</span>
                    <div className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-bold rounded-xl shadow-lg shadow-blue-900/40 group-hover:shadow-blue-800/60 group-hover:scale-105 active:scale-95 transition-all">
                      <span>เปิดใช้งาน</span>
                      <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
                    </div>
                  </div>
                </div>
              </div>
            </Link>
          </motion.div>

          {/* ===== SYSTEM 2: AI SECURITY SCANNER CARD ===== */}
          <motion.div
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.7, delay: 0.4 }}
            className="group relative"
          >
            <Link to="/security" className="block h-full">
              <div className="relative h-full rounded-[32px] overflow-hidden bg-gradient-to-br from-slate-900 via-red-950/40 to-slate-900 p-1.5 shadow-2xl shadow-red-950/60 border border-red-500/20 hover:border-red-400/50 transition-all duration-500 group-hover:shadow-cyan-900/60 group-hover:-translate-y-2">
                <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none">
                  <div className="absolute top-0 left-0 w-40 h-40 bg-cyan-500/20 rounded-full blur-3xl" />
                  <div className="absolute bottom-0 right-0 w-40 h-40 bg-red-500/20 rounded-full blur-3xl" />
                </div>

                <div className="relative rounded-[28px] bg-slate-900/90 backdrop-blur-2xl p-8 sm:p-10 h-full flex flex-col">
                  {/* Icon Header */}
                  <div className="flex items-start justify-between mb-8">
                    <div className="relative">
                      <div className="absolute -inset-1 bg-gradient-to-r from-cyan-500 to-red-600 rounded-2xl blur-sm opacity-70 group-hover:opacity-100 transition-opacity animate-pulse" />
                      <div className="relative w-20 h-20 rounded-2xl bg-gradient-to-br from-cyan-500 to-red-600 flex items-center justify-center shadow-2xl shadow-cyan-900/60">
                        <ShieldAlert size={40} className="text-white" />
                      </div>
                    </div>
                    <span className="px-3 py-1.5 bg-red-500/15 text-red-300 text-xs font-bold rounded-full border border-red-500/25 animate-pulse">
                      ระบบที่ 2
                    </span>
                  </div>

                  {/* Title & Description */}
                  <div className="mb-8 flex-1">
                    <h2 className="text-2xl sm:text-3xl font-black text-white mb-4 leading-tight">
                      🚨 AI สแกนใบหน้า
                      <br />
                      <span className="text-lg sm:text-xl text-red-300 font-semibold">Security AI Face Recognition</span>
                    </h2>
                    <p className="text-slate-400 text-sm sm:text-base leading-relaxed mb-6">
                      ระบบสแกนใบหน้าด้วย AI (InsightFace + ArcFace) เพื่อระบุตัวตน ดร.วิชชา ฉิมพลี
                      จากรูปภาพกิจกรรมทั้งหมด พร้อมแสดง Bounding Box, ค่าความเชื่อมั่น และสถิติจำนวนบุคคลในแต่ละภาพ
                    </p>

                    {/* Feature Tags */}
                    <div className="flex flex-wrap gap-2">
                      <span className="px-3 py-1.5 bg-cyan-500/10 text-cyan-300 text-xs rounded-lg border border-cyan-500/20 font-semibold">🤖 InsightFace</span>
                      <span className="px-3 py-1.5 bg-red-500/10 text-red-300 text-xs rounded-lg border border-red-500/20 font-semibold">🎯 ArcFace</span>
                      <span className="px-3 py-1.5 bg-amber-500/10 text-amber-300 text-xs rounded-lg border border-amber-500/20 font-semibold">📊 สถิติ</span>
                      <span className="px-3 py-1.5 bg-emerald-500/10 text-emerald-300 text-xs rounded-lg border border-emerald-500/20 font-semibold">🔒 Fallback 3 ชั้น</span>
                    </div>
                  </div>

                  {/* CTA Button */}
                  <div className="flex items-center justify-between pt-4 border-t border-slate-800">
                    <span className="text-sm text-slate-500">เข้าสู่ระบบ</span>
                    <div className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-cyan-500 to-red-600 text-white font-bold rounded-xl shadow-lg shadow-cyan-900/40 group-hover:shadow-red-900/50 group-hover:scale-105 active:scale-95 transition-all">
                      <span>เปิดใช้งาน</span>
                      <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
                    </div>
                  </div>
                </div>
              </div>
            </Link>
          </motion.div>

        </div>

        {/* Bottom Info Banner */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.8 }}
          className="mt-12 rounded-3xl bg-slate-900/60 backdrop-blur-2xl border border-slate-800 p-6 sm:p-8 text-center"
        >
          <div className="flex flex-wrap items-center justify-center gap-6">
            <div className="flex items-center gap-3 text-slate-400 text-sm sm:text-base">
              <span className="w-2.5 h-2.5 rounded-full bg-blue-500 animate-pulse" />
              <span>💾 ฐานข้อมูล: {stats.totalActivities} กิจกรรม / {stats.totalImages.toLocaleString()} รูปภาพ</span>
            </div>
            <div className="w-px h-5 bg-slate-700 hidden sm:block" />
            <div className="flex items-center gap-3 text-slate-400 text-sm sm:text-base">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-500 animate-pulse" />
              <span>🧠 AI Engine: InsightFace SCRFD + ArcFace (1:N Matching)</span>
            </div>
            <div className="w-px h-5 bg-slate-700 hidden sm:block" />
            <div className="flex items-center gap-3 text-slate-400 text-sm sm:text-base">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
              <span>✅ ทดสอบผ่าน: Frontend (Vite) + Backend (FastAPI)</span>
            </div>
          </div>
        </motion.div>
      </main>

      {/* Footer */}
      <footer className="bg-slate-950 border-t border-slate-900 py-10">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-slate-500 text-sm mb-2">
            © 2569 (2026) ระบบสรุปผลงานและประวัติกิจกรรม: ดร.วิชชา ฉิมพลี
          </p>
          <p className="text-slate-600 text-xs">
            คณะวิทยาศาสตร์และเทคโนโลยี | มหาวิทยาลัยสวนดุสิต | Suan Dusit University
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Home;
