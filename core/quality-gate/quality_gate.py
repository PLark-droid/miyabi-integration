#!/usr/bin/env python3
"""
miyabi統合技術環境 - Quality Gate System
ハヤシシュンスケ思想に基づく品質保証システム

核心思想: 現実主義・効率化・品質保証
"""

import time
import yaml
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class QualityGateStatus(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    WARNING = "WARNING"
    PENDING = "PENDING"

@dataclass
class QualityMetrics:
    success_rate: float
    quality_score: int
    performance_score: float
    error_count: int
    execution_time: float
    resource_usage: float

@dataclass 
class QualityGateResult:
    gate_name: str
    status: QualityGateStatus
    metrics: QualityMetrics
    message: str
    timestamp: float
    recommendations: List[str]

class MiyabiQualityGate:
    """
    ハヤシシュンスケ式品質保証システム
    
    核心原則:
    1. 現実主義: 実際の成果で判定
    2. 効率化: 自動化された品質チェック
    3. 品質保証: 85%成功率、90点品質スコア
    """
    
    def __init__(self, config_path: str = "config/quality/quality-standards.yaml"):
        # BUG-4修正: logger初期化を_load_configより先に実行
        self.logger = self._setup_logging()
        self.config = self._load_config(config_path)
        
        # BUG-5修正: YAMLのネスト構造を正しく参照
        core = self.config.get('core_standards', {})
        self.success_threshold = core.get('success_threshold', 0.85)
        self.quality_score_min = core.get('quality_score_min', 90)
        self.max_error_count = core.get('max_error_count', 3)
        self.performance_threshold = core.get('performance_threshold', 0.8)
        
    def _load_config(self, config_path: str) -> Dict:
        """設定ファイル読み込み"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            self.logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return {}
            
    def _setup_logging(self) -> logging.Logger:
        """ログ設定（BUG-6修正: ディレクトリ自動作成）"""
        import os
        log_dir = 'logs/quality'
        os.makedirs(log_dir, exist_ok=True)
        
        logger = logging.getLogger('MiyabiQualityGate')
        logger.setLevel(logging.INFO)
        
        # ハンドラー重複防止
        if not logger.handlers:
            fh = logging.FileHandler(os.path.join(log_dir, 'quality-gate.log'))
            sh = logging.StreamHandler()
            fmt = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            fh.setFormatter(fmt)
            sh.setFormatter(fmt)
            logger.addHandler(fh)
            logger.addHandler(sh)
        
        return logger

    def pre_execution_gate(self, task_data: Dict[str, Any]) -> QualityGateResult:
        """
        実行前品質ゲート
        
        チェック項目:
        - タスクの明確性
        - リソース可用性  
        - 競合検出
        """
        start_time = time.time()
        
        # タスク明確性チェック
        clarity_score = self._check_task_clarity(task_data)
        
        # リソース可用性チェック
        resource_available = self._check_resource_availability(task_data)
        
        # 競合検出
        conflicts = self._detect_conflicts(task_data)
        
        execution_time = time.time() - start_time
        
        # 品質メトリクス計算
        quality_score = int(clarity_score * 100)
        success_rate = 1.0 if resource_available and not conflicts else 0.0
        
        metrics = QualityMetrics(
            success_rate=success_rate,
            quality_score=quality_score,
            performance_score=1.0 / execution_time if execution_time > 0 else 1.0,
            error_count=len(conflicts),
            execution_time=execution_time,
            resource_usage=0.1  # 軽量チェックなので低い
        )
        
        # 判定
        status = QualityGateStatus.PASS
        message = "事前チェック合格"
        recommendations = []
        
        if quality_score < self.quality_score_min:
            status = QualityGateStatus.FAIL
            message = f"品質スコア不足: {quality_score} < {self.quality_score_min}"
            recommendations.append("タスクの詳細化が必要")
            
        if not resource_available:
            status = QualityGateStatus.FAIL
            message = "リソース不足"
            recommendations.append("必要なリソースを確保してください")
            
        if conflicts:
            status = QualityGateStatus.WARNING
            message = f"潜在的競合検出: {len(conflicts)}件"
            recommendations.extend([f"競合解決: {c}" for c in conflicts])
            
        return QualityGateResult(
            gate_name="PreExecution",
            status=status,
            metrics=metrics,
            message=message,
            timestamp=time.time(),
            recommendations=recommendations
        )

    def during_execution_gate(self, execution_data: Dict[str, Any]) -> QualityGateResult:
        """
        実行中品質ゲート
        
        リアルタイム監視:
        - 進捗状況
        - エラー発生率
        - パフォーマンス
        """
        start_time = time.time()
        
        progress = execution_data.get('progress', 0.0)
        errors = execution_data.get('errors', [])
        performance = execution_data.get('performance_score', 1.0)
        
        execution_time = time.time() - start_time
        
        # 品質メトリクス
        error_count = len(errors)
        quality_score = max(0, int((1.0 - error_count / 10) * 100))  # エラー数に基づく
        success_rate = min(1.0, progress)
        
        metrics = QualityMetrics(
            success_rate=success_rate,
            quality_score=quality_score,
            performance_score=performance,
            error_count=error_count,
            execution_time=execution_time,
            resource_usage=execution_data.get('resource_usage', 0.5)
        )
        
        # 判定
        status = QualityGateStatus.PASS
        message = f"実行中: 進捗 {progress:.1%}"
        recommendations = []
        
        if error_count > self.max_error_count:
            status = QualityGateStatus.FAIL
            message = f"エラー数上限超過: {error_count} > {self.max_error_count}"
            recommendations.append("実行停止・問題調査を推奨")
            
        elif error_count > 0:
            status = QualityGateStatus.WARNING
            message = f"エラー検出: {error_count}件"
            recommendations.append("エラー原因の確認が必要")
            
        if performance < self.performance_threshold:
            if status == QualityGateStatus.PASS:
                status = QualityGateStatus.WARNING
            message += f" | 性能低下: {performance:.2f}"
            recommendations.append("パフォーマンス最適化が必要")
            
        return QualityGateResult(
            gate_name="DuringExecution",
            status=status,
            metrics=metrics,
            message=message,
            timestamp=time.time(),
            recommendations=recommendations
        )

    def post_execution_gate(self, result_data: Dict[str, Any]) -> QualityGateResult:
        """
        実行後品質ゲート
        
        最終品質判定:
        - 成功判定
        - 品質評価
        - 学習抽出
        """
        start_time = time.time()
        
        success = result_data.get('success', False)
        quality_metrics = result_data.get('quality_metrics', {})
        total_errors = result_data.get('total_errors', 0)
        execution_time_total = result_data.get('execution_time', 0)
        
        # 最終品質スコア計算
        base_score = 100 if success else 50
        error_penalty = min(50, total_errors * 5)  # エラー1個につき5点減点
        final_quality_score = max(0, base_score - error_penalty)
        
        # 成功率計算
        success_rate = 1.0 if success else 0.0
        
        gate_execution_time = time.time() - start_time
        
        metrics = QualityMetrics(
            success_rate=success_rate,
            quality_score=final_quality_score,
            performance_score=1.0 / execution_time_total if execution_time_total > 0 else 1.0,
            error_count=total_errors,
            execution_time=gate_execution_time,
            resource_usage=result_data.get('resource_usage', 0.3)
        )
        
        # ハヤシシュンスケ基準での判定
        status = QualityGateStatus.PASS
        message = "実行完了・品質基準合格"
        recommendations = []
        
        # 85%成功率基準
        if success_rate < self.success_threshold:
            status = QualityGateStatus.FAIL
            message = f"成功率不足: {success_rate:.1%} < {self.success_threshold:.1%}"
            recommendations.append("実行プロセスの見直しが必要")
            
        # 90点品質スコア基準
        if final_quality_score < self.quality_score_min:
            status = QualityGateStatus.FAIL
            message = f"品質スコア不足: {final_quality_score} < {self.quality_score_min}"
            recommendations.append("品質向上施策の実装が必要")
            
        # 学習ポイント抽出
        learning_points = self._extract_learning_points(result_data)
        if learning_points:
            recommendations.extend(learning_points)
            
        self.logger.info(f"Post-execution gate: {status.value} - {message}")
        
        return QualityGateResult(
            gate_name="PostExecution",
            status=status,
            metrics=metrics,
            message=message,
            timestamp=time.time(),
            recommendations=recommendations
        )

    def _check_task_clarity(self, task_data: Dict[str, Any]) -> float:
        """タスク明確性チェック"""
        required_fields = ['objective', 'method', 'success_criteria']
        clarity_score = 0.0
        
        for field in required_fields:
            if field in task_data and task_data[field]:
                clarity_score += 1.0 / len(required_fields)
                
        return clarity_score

    def _check_resource_availability(self, task_data: Dict[str, Any]) -> bool:
        """リソース可用性チェック"""
        # 簡易実装: 実際にはCPU、メモリ、APIレート制限等をチェック
        return True

    def _detect_conflicts(self, task_data: Dict[str, Any]) -> List[str]:
        """競合検出"""
        # 簡易実装: 実際には他のタスクとの競合をチェック
        conflicts = []
        
        if task_data.get('resource_intensive', False):
            conflicts.append("リソース集約的タスクとの潜在的競合")
            
        return conflicts

    def _extract_learning_points(self, result_data: Dict[str, Any]) -> List[str]:
        """学習ポイント抽出"""
        learning_points = []
        
        if result_data.get('total_errors', 0) > 0:
            learning_points.append("エラーパターンの分析と予防策の検討")
            
        if result_data.get('execution_time', 0) > 300:  # 5分以上
            learning_points.append("実行時間最適化の検討")
            
        return learning_points


def main():
    """テスト実行"""
    qg = MiyabiQualityGate()
    
    # テストデータ
    test_task = {
        'objective': 'miyabi環境のセットアップ',
        'method': 'スクリプト実行',
        'success_criteria': '環境構築完了'
    }
    
    # 事前チェック
    pre_result = qg.pre_execution_gate(test_task)
    print(f"事前チェック: {pre_result.status.value} - {pre_result.message}")
    
    # 実行中チェック
    exec_data = {
        'progress': 0.7,
        'errors': [],
        'performance_score': 0.9
    }
    during_result = qg.during_execution_gate(exec_data)
    print(f"実行中チェック: {during_result.status.value} - {during_result.message}")
    
    # 事後チェック  
    result_data = {
        'success': True,
        'total_errors': 1,
        'execution_time': 120
    }
    post_result = qg.post_execution_gate(result_data)
    print(f"事後チェック: {post_result.status.value} - {post_result.message}")


if __name__ == "__main__":
    main()