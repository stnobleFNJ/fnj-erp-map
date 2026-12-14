<?php
// 이 파일을 config.php로 복사해 값을 채웁니다. config.php는 Git에 올리지 않습니다(.gitignore).
// deploy.cjs는 config.php가 없으면 계정 정보 파일로 새로 만듭니다.
return [
  'db_host'=>'localhost',
  'db_name'=>'DB 이름',
  'db_user'=>'DB 아이디',
  'db_pass'=>'DB 비밀번호',
  'hosts'=>['example.cafe24.com'],      // 접속을 허용할 주소(소문자)
  'setup_key'=>'',                       // 첫 관리자 계정을 만들 때만 쓰는 긴 무작위 값
  'sync_key'=>'',   // 저장소의 scripts/master_inbox.py가 마스터코드 입력을 받아 가고 반영 여부를 보낼 때 쓰는 키(deploy.cjs가 채움)
];
