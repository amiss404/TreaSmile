import time
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

class PerformanceMiddleware(MiddlewareMixin):
    """
    性能监控中间件，用于跟踪请求处理时间和资源使用情况
    """
    
    def process_request(self, request):
        """
        在请求处理前记录开始时间
        """
        request.start_time = time.time()
        return None

    def process_response(self, request, response):
        """
        在响应返回前计算处理时间并记录日志
        """
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            path = request.path
            method = request.method
            status_code = response.status_code
            
            # 记录慢请求（超过1秒）
            if duration > 1.0:
                logger.warning(
                    f"SLOW REQUEST: {method} {path} took {duration:.2f}s "
                    f"(status: {status_code})"
                )
            else:
                logger.info(
                    f"REQUEST: {method} {path} took {duration:.2f}s "
                    f"(status: {status_code})"
                )
        
        return response