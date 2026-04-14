from django.db import models


class StudyRoom(models.Model):
    """自习室模型"""

    code = models.CharField(max_length=64, unique=True, help_text='自习室编码，如 A-101')
    name = models.CharField(max_length=128, help_text='自习室名称')
    building = models.CharField(max_length=128, blank=True, default='', help_text='所属楼宇')
    department = models.CharField(max_length=128, blank=True, default='', help_text='所属院系')
    capacity = models.PositiveIntegerField(default=0, help_text='容量（座位数）')
    open_time = models.TimeField(help_text='开放时间')
    close_time = models.TimeField(help_text='关闭时间')
    is_overnight = models.BooleanField(default=False, help_text='是否通宵开放')
    is_active = models.BooleanField(default=True, help_text='是否启用')
    description = models.TextField(blank=True, default='', help_text='备注描述')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'resources_study_room'
        verbose_name = '自习室'
        verbose_name_plural = '自习室'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f'{self.code} - {self.name}'


class Seat(models.Model):
    """座位模型"""

    room = models.ForeignKey(StudyRoom, on_delete=models.CASCADE, related_name='seats', db_column='room_id')
    seat_no = models.CharField(max_length=64, help_text='座位编号，如 A101-01')
    has_power = models.BooleanField(default=False, help_text='是否带电源插座')
    is_window = models.BooleanField(default=False, help_text='是否靠窗')
    is_active = models.BooleanField(default=True, help_text='是否启用')
    remark = models.CharField(max_length=255, blank=True, default='', help_text='备注')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'resources_seat'
        verbose_name = '座位'
        verbose_name_plural = '座位'
        ordering = ['-created_at']
        unique_together = [['room', 'seat_no']]
        indexes = [
            models.Index(fields=['seat_no']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f'{self.room.code} - {self.seat_no}'