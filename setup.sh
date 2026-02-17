#!/bin/bash

# miyabi統合技術環境 セットアップスクリプト
# ハヤシシュンスケ思想に基づく環境構築

echo "🏛️ miyabi統合技術環境セットアップ開始"
echo "ハヤシシュンスケ思想 × OpenClaw統合"
echo "=================================="

# 環境チェック
echo "📋 環境チェック中..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3が見つかりません"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "⚠️ Node.jsが見つかりません。インストールを推奨"
fi

# tmux環境構築
echo "🚀 tmux環境構築中..."
if ! command -v tmux &> /dev/null; then
    echo "📦 tmuxをインストール中..."
    brew install tmux
fi

# Python依存関係
echo "🐍 Python環境準備中..."
pip3 install pyyaml dataclasses-json

# ディレクトリ権限設定
echo "🔧 権限設定中..."
chmod +x scripts/setup/*
chmod +x scripts/deploy/*
chmod +x scripts/test/*

# 設定ファイル確認
echo "⚙️ 設定確認中..."
if [ -f "config/quality/quality-standards.yaml" ]; then
    echo "✅ 品質基準設定: OK"
else
    echo "❌ 品質基準設定が見つかりません"
    exit 1
fi

if [ -f "core/central-command/central-command.yaml" ]; then
    echo "✅ 中央指令システム設定: OK" 
else
    echo "❌ 中央指令システム設定が見つかりません"
    exit 1
fi

# 瞬く景色の法則テスト
echo "⚡ 瞬く景色の法則テスト中..."
cd templates/agent/
python3 flickering_scenery.py
if [ $? -eq 0 ]; then
    echo "✅ 瞬く景色の法則: 動作確認OK"
else
    echo "❌ 瞬く景色の法則: 動作確認失敗"
    exit 1
fi
cd ../..

# ログディレクトリ準備
echo "📝 ログ環境準備中..."
mkdir -p logs/{dev,business,support,central}
chmod 755 logs/*

# 完了
echo ""
echo "🎉 miyabi統合技術環境セットアップ完了！"
echo ""
echo "🎯 次のステップ:"
echo "1. 瞬く景色の法則テスト:"
echo "   python3 templates/agent/flickering_scenery.py"
echo ""
echo "2. 品質管理システムテスト:"
echo "   python3 core/quality-gate/quality_gate.py"
echo ""
echo "3. 中央指令システム起動:"
echo "   python3 core/central-command/central_command.py"
echo ""
echo "4. 3層ソサイアティー確認:"
echo "   ls -la societies/{dev,business,support}/"
echo ""
echo "ハヤシシュンスケ思想による「完全なるソサイアティー」実装準備完了！🦥✨"
echo ""
echo "詳細ドキュメント: docs/"
echo "設定ファイル: config/"
echo "ログ出力: logs/"